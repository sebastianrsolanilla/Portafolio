// Desplegable de proyectos del menú. En escritorio se abre con hover o foco
// (CSS); aquí solo se cubre lo que el CSS no puede: pantallas táctiles grandes
// (primer toque abre, segundo navega) y cerrar con Escape o tocando fuera.
const items = document.querySelectorAll(".nav-item--projects");
const desktop = window.matchMedia("(min-width: 801px)");
const touch = window.matchMedia("(hover: none)");

items.forEach((item) => {
  const link = item.querySelector(".nav-item__link");
  link?.addEventListener("click", (event) => {
    if (!desktop.matches || !touch.matches) return;
    if (!item.classList.contains("is-open")) {
      event.preventDefault();
      item.classList.add("is-open");
    }
  });
});

document.addEventListener("click", (event) => {
  items.forEach((item) => {
    if (!item.contains(event.target)) item.classList.remove("is-open");
  });
});

document.addEventListener("keydown", (event) => {
  if (event.key !== "Escape") return;
  items.forEach((item) => {
    item.classList.remove("is-open");
    if (item.contains(document.activeElement)) document.activeElement.blur();
  });
});
