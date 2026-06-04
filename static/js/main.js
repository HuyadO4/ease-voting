const nav = document.querySelector("body > header nav");
const navToggle = document.getElementById("nav-toggle");
const navMenu = document.getElementById("nav-menu");

if (nav && navToggle && navMenu) {
  const desktopQuery = window.matchMedia("(min-width: 1101px)");

  const syncNavState = (isDesktop) => {
    const isOpen = isDesktop ? true : nav.dataset.menuOpen === "true";

    nav.dataset.menuOpen = isOpen ? "true" : "false";
    navToggle.setAttribute("aria-expanded", String(isOpen));

    if (isDesktop) {
      navMenu.removeAttribute("hidden");
    } else {
      navMenu.toggleAttribute("hidden", !isOpen);
    }
  };

  nav.dataset.menuOpen = "false";
  syncNavState(desktopQuery.matches);

  navToggle.addEventListener("click", () => {
    if (desktopQuery.matches) {
      return;
    }

    nav.dataset.menuOpen = nav.dataset.menuOpen === "true" ? "false" : "true";
    syncNavState(false);
  });

  navMenu.querySelectorAll("a").forEach((link) => {
    link.addEventListener("click", () => {
      if (!desktopQuery.matches) {
        nav.dataset.menuOpen = "false";
        syncNavState(false);
      }
    });
  });

  const onViewportChange = (event) => {
    if (event.matches) {
      nav.dataset.menuOpen = "true";
      syncNavState(true);
      return;
    }

    nav.dataset.menuOpen = "false";
    syncNavState(false);
  };

  if (typeof desktopQuery.addEventListener === "function") {
    desktopQuery.addEventListener("change", onViewportChange);
  } else {
    desktopQuery.addListener(onViewportChange);
  }
}
