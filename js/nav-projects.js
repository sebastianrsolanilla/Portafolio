// Desplegable de proyectos del menú. Con ratón se abre al pasar el cursor
// (CSS). En pantallas táctiles el primer toque en WORK lo abre y el segundo
// navega. Se cierra con Escape o tocando fuera.
const items = document.querySelectorAll(".nav-item--projects");
const canHover = window.matchMedia("(hover: hover) and (pointer: fine)");

items.forEach((item) => {
  const link = item.querySelector(".nav-item__link");
  link?.setAttribute("aria-haspopup", "true");
  link?.setAttribute("aria-expanded", "false");
  const setOpen = (open) => {
    item.classList.toggle("is-open", open);
    link?.setAttribute("aria-expanded", String(open));
  };
  item.addEventListener("mouseenter", () => link?.setAttribute("aria-expanded", "true"));
  item.addEventListener("mouseleave", () => { if (!item.classList.contains("is-open")) link?.setAttribute("aria-expanded", "false"); });
  link?.addEventListener("click", (event) => {
    if (canHover.matches) return;
    if (!item.classList.contains("is-open")) {
      event.preventDefault();
      event.stopImmediatePropagation();
      setOpen(true);
    }
  });
  item._setOpen = setOpen;
});

document.addEventListener("click", (event) => {
  items.forEach((item) => { if (!item.contains(event.target)) item._setOpen(false); });
});

document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  items.forEach((item) => {
    item._setOpen(false);
    if (item.contains(document.activeElement)) document.activeElement.blur();
  });
});
