import { renderToString } from "@plantuml/core/plantuml.js";

function mostrarAviso(destino) {
	const aviso = destino.parentElement?.querySelector("[data-aviso]");
	if (aviso) aviso.hidden = false;
}

async function montar() {
	const bloques = document.querySelectorAll("[data-puml]");
	await Promise.all(
		[...bloques].map(async (bloque) => {
			try {
				const respuesta = await fetch(bloque.dataset.puml, {
					signal: AbortSignal.timeout(8000),
				});
				if (!respuesta.ok) throw new Error("fuente no disponible");
				const lineas = (await respuesta.text()).split(/\r?\n/);
				renderToString(
					lineas,
					(svg) => {
						bloque.innerHTML = svg;
					},
					() => mostrarAviso(bloque),
				);
			} catch {
				mostrarAviso(bloque);
			}
		}),
	);
}

if (document.readyState === "loading") {
	document.addEventListener("DOMContentLoaded", montar, { once: true });
} else {
	montar();
}
