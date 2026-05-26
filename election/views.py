import csv
import secrets

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from import_export.formats.base_formats import CSV
from tablib import Dataset

from .forms import (
    AccreditationForm,
    AccreditationFormEmail,
    AccreditationResource,
    AccreditationResourceEmail,
    ChooseForm,
    CodeVerificationForm,
    ElectionForm,
    ElectionItemForm,
    ManualVoterForm,
)
from .models import (
    Accredated,
    AccredatedEmail,
    AuditLog,
    Ballot,
    Election,
    ElectionItem,
    ImportedEmail,
)
from .services import send_verification_code_email


def _client_ip(request):
    forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if forwarded_for:
        return forwarded_for.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


def _user_is_election_owner(user, election):
    return user.is_authenticated and hasattr(user, 'profile') and user.profile == election.owner


def _log_action(request, election, action, description='', metadata=None):
    AuditLog.objects.create(
        election=election,
        actor=request.user if request.user.is_authenticated else None,
        action=action,
        description=description,
        ip_address=_client_ip(request),
        metadata=metadata or {},
    )


def _get_session_token(request, election):
    token_id = request.session.get(f"verified_token_{election.id}")
    if not token_id:
        return None
    return ImportedEmail.objects.filter(id=token_id, owner=election).select_related('email').first()


def _election_results(election):
    total_ballots = election.ballots.count()
    results = []

    for position in election.election_items.prefetch_related('choose').all():
        candidate_rows = []
        position_total = position.choose.aggregate(total=Count('ballots'))['total'] or 0
        for candidate in position.choose.all():
            vote_count = candidate.ballots.count()
            percentage = round((vote_count / position_total) * 100, 2) if position_total else 0
            candidate_rows.append({
                'candidate': candidate,
                'votes': vote_count,
                'percentage': percentage,
            })

        winner = None
        if candidate_rows:
            winner = max(candidate_rows, key=lambda row: row['votes'])

        results.append({
            'position': position,
            'candidates': candidate_rows,
            'winner': winner,
            'total_votes': position_total,
        })

    return results, total_ballots


def _sync_access_email_for_voter(voter):
    if not voter.email:
        return None

    access_email, _ = AccredatedEmail.objects.get_or_create(
        owner=voter.owner,
        email=voter.email.strip().lower(),
    )
    token = ImportedEmail.objects.filter(owner=voter.owner, email=access_email).first()
    if token:
        return token

    code = secrets.token_urlsafe(8)[:10]
    while ImportedEmail.objects.filter(code=code).exists():
        code = secrets.token_urlsafe(8)[:10]
    return ImportedEmail.objects.create(owner=voter.owner, email=access_email, code=code)


def election(request):
    elect = Election.objects.all().order_by('-created')
    return render(request, 'election.html', {'elect': elect, 'page': 'election'})


@login_required
def make(request):
    if request.method == 'POST':
        form = ElectionForm(request.POST)
        if form.is_valid():
            created_election = form.save(commit=False)
            created_election.owner = request.user.profile
            created_election.save()
            _log_action(
                request,
                created_election,
                AuditLog.ACTION_ELECTION_CREATED,
                'Election created.',
            )
            messages.success(request, 'Your verified voter election has been created.')
            return redirect('realAdmin', pk=created_election.id)
    else:
        form = ElectionForm()

    return render(request, 'items.html', {'form': form, 'page': 'make'})


@login_required
def editElection(request, pk):
    election = get_object_or_404(Election, id=pk)
    if not _user_is_election_owner(request.user, election):
        messages.error(request, 'Only the election owner can edit this election.')
        return redirect('singleElection', pk=election.id)

    if election.ballots.exists() and election.status in [Election.STATUS_ACTIVE, Election.STATUS_CLOSED]:
        messages.error(request, 'This election can no longer be edited because voting has started.')
        return redirect('realAdmin', pk=election.id)

    form = ElectionForm(instance=election)
    if request.method == 'POST':
        form = ElectionForm(request.POST, instance=election)
        if form.is_valid():
            form.save()
            _log_action(
                request,
                election,
                AuditLog.ACTION_ELECTION_UPDATED,
                'Election settings updated.',
            )
            messages.success(request, 'Election updated successfully.')
            return redirect('realAdmin', pk=election.id)

    return render(request, 'items.html', {'form': form, 'page': 'edit', 'election': election})


def electionItem(request):
    return redirect('election')


def polls(request, pk):
    poll = get_object_or_404(ElectionItem, id=pk)
    return redirect('singleElection', pk=poll.election.id)


def singleElection(request, pk):
    election = get_object_or_404(
        Election.objects.prefetch_related('election_items__choose'),
        id=pk,
    )
    items = election.election_items.all()
    is_admin = _user_is_election_owner(request.user, election)

    if is_admin:
        return render(
            request,
            'single.html',
            {
                'single': election,
                'items': items,
                'is_admin': True,
                'page': 'single',
            },
        )

    token = _get_session_token(request, election)
    if not token:
        return redirect('verify_code', election_id=election.id)

    votable_items = [item for item in items if item.choose.exists()]
    empty_positions = [item for item in items if not item.choose.exists()]

    if request.method == 'POST':
        if token.has_voted:
            messages.error(request, 'This voting code has already submitted a ballot.')
            return redirect('singleElection', pk=election.id)

        if not election.can_accept_votes:
            messages.error(request, 'This election is not currently accepting votes.')
            return redirect('singleElection', pk=election.id)

        chosen_items = []
        missing_positions = []

        for position in votable_items:
            field_name = f'position_{position.id}'
            selected_candidate_id = request.POST.get(field_name)

            if not selected_candidate_id:
                missing_positions.append(position.position)
                continue

            selected_candidate = position.choose.filter(id=selected_candidate_id).first()
            if selected_candidate is None:
                messages.error(
                    request,
                    'One of your selections was invalid. Please review the ballot and try again.',
                )
                return redirect('singleElection', pk=election.id)

            chosen_items.append(selected_candidate)

        if missing_positions:
            messages.error(request, 'Please select one candidate for every listed position.')
        elif not chosen_items:
            messages.error(request, 'This election does not have any candidates available for voting yet.')
        else:
            receipt_code = secrets.token_urlsafe(16)[:32]
            with transaction.atomic():
                for candidate in chosen_items:
                    Ballot.objects.create(election=election, candidate=candidate)

                token.has_voted = True
                token.voted_at = timezone.now()
                token.receipt_code = receipt_code
                token.save(update_fields=['has_voted', 'voted_at', 'receipt_code'])

                if token.email and token.email.email:
                    voter_record = Accredated.objects.filter(
                        owner=election,
                        email__iexact=token.email.email,
                    ).first()
                    if voter_record:
                        voter_record.has_voted = True
                        voter_record.voted_at = token.voted_at
                        voter_record.receipt_code = receipt_code
                        voter_record.save(update_fields=['has_voted', 'voted_at', 'receipt_code'])

                _log_action(
                    request,
                    election,
                    AuditLog.ACTION_VOTE_SUBMITTED,
                    'A verified voter submitted a ballot.',
                    {'positions_voted': len(chosen_items)},
                )

            request.session.pop(f"verified_token_{election.id}", None)
            request.session[f"receipt_{election.id}"] = receipt_code
            if request.user.is_authenticated:
                logout(request)
            return redirect('vote_success', election_id=election.id)

    context = {
        'single': election,
        'items': items,
        'votable_items': votable_items,
        'empty_positions': empty_positions,
        'has_voted': token.has_voted,
        'is_admin': False,
        'page': 'single',
        'token': token,
    }
    return render(request, 'single.html', context)


def verify_code(request, election_id):
    election = get_object_or_404(Election, id=election_id)

    if _user_is_election_owner(request.user, election):
        return redirect('singleElection', pk=election.id)

    if request.method == 'POST':
        form = CodeVerificationForm(request.POST)
        if form.is_valid():
            entered_code = form.cleaned_data['code'].strip()
            token = ImportedEmail.objects.filter(code=entered_code, owner=election).select_related('email').first()

            if not token:
                form.add_error('code', 'Invalid code. Please try again.')
            elif not election.can_accept_votes and not token.has_voted:
                form.add_error('code', 'This election is not currently accepting votes.')
            else:
                request.session[f"verified_token_{election.id}"] = token.id
                return redirect('singleElection', pk=election.id)
    else:
        form = CodeVerificationForm()

    return render(request, 'verify_code.html', {'form': form, 'election': election})


def voteSuccess(request, election_id):
    election = get_object_or_404(Election, id=election_id)
    receipt_code = request.session.get(f"receipt_{election.id}")
    return render(request, 'vote-success.html', {'election': election, 'receipt_code': receipt_code})


def singlePoll(request, pk):
    poll = get_object_or_404(ElectionItem, id=pk)
    return redirect('singleElection', pk=poll.election.id)


@login_required
def electionAdmin(request, pk):
    admin = get_object_or_404(Election, id=pk)
    if not _user_is_election_owner(request.user, admin):
        messages.error(request, 'Only the election owner can manage this election.')
        return redirect('singleElection', pk=admin.id)

    if admin.status == Election.STATUS_ACTIVE:
        messages.error(request, 'You cannot add positions while voting is active.')
        return redirect('realAdmin', pk=admin.id)

    if request.method == 'POST':
        pos = ElectionItemForm(request.POST)
        if pos.is_valid():
            position = pos.save(commit=False)
            position.election = admin
            position.save()
            _log_action(request, admin, AuditLog.ACTION_ELECTION_UPDATED, f'Position added: {position.position}.')
            messages.success(request, 'Position created successfully.')
            return redirect('realAdmin', pk=admin.id)
    else:
        pos = ElectionItemForm()

    return render(request, 'election-admin.html', {'admin': admin, 'pos': pos})


@login_required
def realAdmin(request, pk):
    single = get_object_or_404(Election.objects.prefetch_related('election_items__choose'), id=pk)
    if not _user_is_election_owner(request.user, single):
        messages.error(request, 'Only the election owner can manage this election.')
        return redirect('singleElection', pk=single.id)

    items = single.election_items.all()
    voters = single.accredated.all()
    verified_emails = single.accredated_email.all()
    results, total_ballots = _election_results(single)
    voters_voted = single.imported_email.filter(has_voted=True).count()
    return render(
        request,
        'real-admin.html',
        {
            'single': single,
            'items': items,
            'voters': voters,
            'verified_emails': verified_emails,
            'results': results,
            'total_votes': total_ballots,
            'votes_cast': voters_voted,
            'audit_logs': single.audit_logs.all()[:10],
        },
    )


@login_required
def updateElectionStatus(request, pk, status):
    election = get_object_or_404(Election, id=pk)
    if not _user_is_election_owner(request.user, election):
        messages.error(request, 'Only the election owner can update this election.')
        return redirect('singleElection', pk=election.id)

    allowed_statuses = {choice[0] for choice in Election.STATUS_CHOICES}
    if request.method != 'POST' or status not in allowed_statuses:
        messages.error(request, 'Invalid status update.')
        return redirect('realAdmin', pk=election.id)

    if status == Election.STATUS_ACTIVE and (not election.start_datetime or not election.end_datetime):
        messages.error(request, 'Set start and end times before opening the election.')
        return redirect('realAdmin', pk=election.id)

    old_status = election.status
    election.status = status
    election.save(update_fields=['status', 'updated'])
    _log_action(
        request,
        election,
        AuditLog.ACTION_ELECTION_STATUS_CHANGED,
        f'Status changed from {old_status} to {status}.',
        {'old_status': old_status, 'new_status': status},
    )
    messages.success(request, f'Election status updated to {election.get_status_display()}.')
    return redirect('realAdmin', pk=election.id)


@login_required
def addChoose(request, pk):
    candidate = get_object_or_404(ElectionItem.objects.select_related('election'), id=pk)
    if not _user_is_election_owner(request.user, candidate.election):
        messages.error(request, 'Only the election owner can add candidates.')
        return redirect('singleElection', pk=candidate.election.id)

    if candidate.election.status == Election.STATUS_ACTIVE:
        messages.error(request, 'You cannot add candidates while voting is active.')
        return redirect('realAdmin', pk=candidate.election.id)

    if request.method == 'POST':
        poll = ChooseForm(request.POST, request.FILES)
        if poll.is_valid():
            created_candidate = poll.save(commit=False)
            created_candidate.owner = candidate
            created_candidate.save()
            _log_action(
                request,
                candidate.election,
                AuditLog.ACTION_CANDIDATE_ADDED,
                f'Candidate added to {candidate.position}.',
                {'candidate_name': created_candidate.name, 'position': candidate.position},
            )
            messages.success(request, 'Candidate added successfully.')
            return redirect('realAdmin', pk=candidate.election.id)
    else:
        poll = ChooseForm()

    context = {'poll': poll, 'candidate': candidate}
    return render(request, 'add-choose.html', context)


@login_required
def addVoter(request, pk):
    election = get_object_or_404(Election, id=pk)
    if not _user_is_election_owner(request.user, election):
        messages.error(request, 'Only the election owner can add voters.')
        return redirect('singleElection', pk=election.id)

    form = ManualVoterForm(election=election)
    if request.method == 'POST':
        form = ManualVoterForm(request.POST, election=election)
        if form.is_valid():
            voter = form.save(commit=False)
            voter.owner = election
            voter.save()
            token = _sync_access_email_for_voter(voter)

            if token and voter.email:
                send_verification_code_email(
                    recipient_email=voter.email,
                    code=token.code,
                    election_name=election.name_of_election,
                    deadline=election.end_datetime,
                    instructions=election.voting_instructions,
                )
                _log_action(request, election, AuditLog.ACTION_CODE_SENT, 'Voting code sent to one voter.')

            _log_action(request, election, AuditLog.ACTION_VOTER_IMPORTED, 'One voter was added manually.')
            messages.success(request, 'Voter added successfully.')
            return redirect('realAdmin', pk=election.id)

    return render(request, 'voter-form.html', {'form': form, 'single': election})


@login_required
def import_data(request, pk):
    single = get_object_or_404(Election, id=pk)
    if not _user_is_election_owner(request.user, single):
        messages.error(request, 'Only the election owner can import voter data.')
        return redirect('singleElection', pk=single.id)

    import_page = single.accredated.all()

    if request.method == 'POST':
        form = AccreditationForm(request.POST, request.FILES)

        if form.is_valid():
            import_file = form.cleaned_data['import_file']

            try:
                data = import_file.read().decode('utf-8-sig').strip()
                dataset = Dataset()
                dataset.load(data, format='csv')

                resource = AccreditationResource()
                result = resource.import_data(dataset, dry_run=True, raise_errors=True, election=single)

                if not result.has_errors():
                    before_count = single.accredated.count()
                    resource.import_data(dataset, dry_run=False, election=single)
                    imported_count = single.accredated.count() - before_count

                    sent_count = 0
                    for voter in single.accredated.filter(email__isnull=False).exclude(email=''):
                        token = _sync_access_email_for_voter(voter)
                        if token:
                            send_verification_code_email(
                                recipient_email=voter.email,
                                code=token.code,
                                election_name=single.name_of_election,
                                deadline=single.end_datetime,
                                instructions=single.voting_instructions,
                            )
                            sent_count += 1

                    _log_action(
                        request,
                        single,
                        AuditLog.ACTION_VOTER_IMPORTED,
                        'Voter CSV imported.',
                        {'imported_count': imported_count, 'codes_sent': sent_count},
                    )
                    messages.success(request, f'Voter list imported successfully. Codes sent: {sent_count}.')
                    return redirect('realAdmin', pk=single.id)

                errors = []
                for row_num, row_errors in result.row_errors():
                    for err in row_errors:
                        errors.append(f"Row {row_num}: {err.error}")
                messages.error(request, 'Import failed: ' + ' | '.join(errors))

            except Exception as exc:
                messages.error(request, f'Error: {str(exc)}')
        else:
            messages.error(request, 'Invalid form submission.')
    else:
        form = AccreditationForm()

    context = {'form': form, 'single': single, 'page': 'admin', 'import_page': import_page}
    return render(request, 'accreditation.html', context)


@login_required
def import_email(request, pk):
    single = get_object_or_404(Election, id=pk)
    if not _user_is_election_owner(request.user, single):
        messages.error(request, 'Only the election owner can import email addresses.')
        return redirect('singleElection', pk=single.id)

    import_page = single.accredated_email.all()
    resources = [AccreditationResourceEmail]
    import_formats = [CSV]

    if request.method == 'POST':
        form = AccreditationFormEmail(
            resources=resources,
            import_formats=import_formats,
            data=request.POST,
            files=request.FILES,
        )
        if form.is_valid():
            import_file = form.cleaned_data['import_file']

            try:
                data = import_file.read().decode('utf-8-sig').strip()
                dataset = Dataset()
                dataset.load(data, format='csv')
                uploaded_emails = {
                    str((row.get('email') or row.get('Email') or '')).strip().lower()
                    for row in dataset.dict
                    if row.get('email') or row.get('Email')
                }

                accreditation_resource = AccreditationResourceEmail()
                result = accreditation_resource.import_data(
                    dataset,
                    dry_run=True,
                    raise_errors=True,
                    user=request.user,
                    election=single,
                )

                if not result.has_errors():
                    before_count = single.accredated_email.count()
                    accreditation_resource.import_data(dataset, dry_run=False, user=request.user, election=single)
                    imported_count = single.accredated_email.count() - before_count

                    imported_codes = [
                        imported_code
                        for imported_code in ImportedEmail.objects.filter(owner=single).select_related('email')
                        if imported_code.email
                        and imported_code.email.email
                        and imported_code.email.email.strip().lower() in uploaded_emails
                    ]

                    for imported_code in imported_codes:
                        send_verification_code_email(
                            recipient_email=imported_code.email.email,
                            code=imported_code.code,
                            election_name=single.name_of_election,
                            deadline=single.end_datetime,
                            instructions=single.voting_instructions,
                        )

                    _log_action(
                        request,
                        single,
                        AuditLog.ACTION_EMAIL_IMPORTED,
                        'Verification email CSV imported.',
                        {'imported_count': imported_count, 'codes_sent': len(imported_codes)},
                    )
                    messages.success(
                        request,
                        f'Email list imported and verification codes sent successfully. Codes sent: {len(imported_codes)}.',
                    )
                    return redirect('realAdmin', pk=single.id)

                error_messages = []
                for row_number, errors in result.row_errors():
                    for err in errors:
                        error_messages.append(f"Row {row_number}: {str(err.error)}")
                messages.error(request, f'Failed to import data. Errors: {"; ".join(error_messages)}')
            except Exception as exc:
                messages.error(request, f'An error occurred: {str(exc)}')
        else:
            messages.error(request, 'Failed to import data. Form is invalid.')
    else:
        form = AccreditationFormEmail(resources=resources, import_formats=import_formats)

    context = {'form': form, 'single': single, 'page': 'admin', 'import_page': import_page}
    return render(request, 'email.html', context)


def electionResults(request, pk):
    election = get_object_or_404(Election.objects.prefetch_related('election_items__choose'), id=pk)
    is_owner = _user_is_election_owner(request.user, election)
    token = _get_session_token(request, election)
    has_voter_access = bool(token)

    if not is_owner and not has_voter_access:
        messages.error(request, 'Enter your access code to view this election.')
        return redirect('verify_code', election_id=election.id)

    if not is_owner and not election.results_are_visible:
        messages.error(request, 'Results are not available yet.')
        return redirect('singleElection', pk=election.id)

    results, total_ballots = _election_results(election)
    accredited_count = election.accredated.count() or election.imported_email.count()
    voters_voted = election.imported_email.filter(has_voted=True).count()
    turnout = round((voters_voted / accredited_count) * 100, 2) if accredited_count else 0

    if is_owner:
        _log_action(request, election, AuditLog.ACTION_RESULTS_VIEWED, 'Results viewed.')

    return render(
        request,
        'results.html',
        {
            'election': election,
            'results': results,
            'total_votes': voters_voted,
            'total_ballots': total_ballots,
            'accredited_count': accredited_count,
            'turnout': turnout,
            'is_owner': is_owner,
            'has_voter_access': has_voter_access,
        },
    )


@login_required
def exportResults(request, pk):
    election = get_object_or_404(Election, id=pk)
    if not _user_is_election_owner(request.user, election):
        messages.error(request, 'Only the election owner can export results.')
        return redirect('singleElection', pk=election.id)

    results, total_ballots = _election_results(election)
    voters_voted = election.imported_email.filter(has_voted=True).count()
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{election.id}-results.csv"'
    writer = csv.writer(response)
    writer.writerow(['Election', election.name_of_election])
    writer.writerow(['Status', election.get_status_display()])
    writer.writerow(['Voters who voted', voters_voted])
    writer.writerow(['Total ballot selections', total_ballots])
    writer.writerow([])
    writer.writerow(['Position', 'Candidate', 'Votes', 'Percentage'])
    for position_result in results:
        for row in position_result['candidates']:
            writer.writerow([
                position_result['position'].position,
                row['candidate'].name,
                row['votes'],
                row['percentage'],
            ])

    _log_action(request, election, AuditLog.ACTION_RESULTS_EXPORTED, 'Results exported as CSV.')
    return response


@login_required
def auditLogs(request, pk):
    election = get_object_or_404(Election, id=pk)
    if not _user_is_election_owner(request.user, election) and not request.user.is_staff:
        messages.error(request, 'You do not have permission to view these audit logs.')
        return redirect('singleElection', pk=election.id)

    return render(request, 'audit-logs.html', {'election': election, 'logs': election.audit_logs.all()})


def test_email(request):
    try:
        send_mail(
            'Test Email',
            'This is a test email from your Django app.',
            settings.DEFAULT_FROM_EMAIL,
            [settings.DEFAULT_FROM_EMAIL],
            fail_silently=False,
        )
        return HttpResponse('Test email sent successfully!')
    except Exception as exc:
        return HttpResponse(f'Failed to send email: {str(exc)}')
