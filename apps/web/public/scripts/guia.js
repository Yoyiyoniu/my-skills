function actualizar() {
	const guia = document.querySelector("[data-guia]");
	if (!guia) return;

	const enlaces = [...guia.querySelectorAll("a[href^='#']")];
	let activo = enlaces[0];

	for (const enlace of enlaces) {
		const id = decodeURIComponent(enlace.hash.slice(1));
		const titulo = document.getElementById(id);
		if (titulo && titulo.getBoundingClientRect().top <= 140) activo = enlace;
	}

	for (const enlace of enlaces) {
		if (enlace === activo) enlace.setAttribute("aria-current", "true");
		else enlace.removeAttribute("aria-current");
	}
}

let pendiente = false;
function alScroll() {
	if (pendiente) return;
	pendiente = true;
	requestAnimationFrame(() => {
		actualizar();
		pendiente = false;
	});
}

document.addEventListener("scroll", alScroll, { passive: true });
window.addEventListener("resize", alScroll);

if (document.readyState === "loading") {
	document.addEventListener("DOMContentLoaded", actualizar, { once: true });
} else {
	actualizar();
}
