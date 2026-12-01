export type Fuente = {
	etiqueta: string;
	detalle: string;
};

export const fuentes: Record<string, Fuente> = {
	"ieee-610": {
		etiqueta: "IEEE Std 610.12-1990",
		detalle: "Definición de requisito como condición o capacidad del usuario.",
	},
	"iso-29148": {
		etiqueta: "ISO/IEC/IEEE 29148:2018",
		detalle: "Definición de requisito como traducción de una necesidad y sus restricciones.",
	},
	"uabc-unidad-1-5": {
		etiqueta: "UABC · Unidad 1.5",
		detalle: "Material de Ingeniería de Requisitos de Software, diapositivas 2 a 13.",
	},
	"uabc-diapositiva-2": {
		etiqueta: "UABC · Unidad 1.5 · diapositiva 2",
		detalle: "Definiciones de requisito y lenguaje natural.",
	},
	"uabc-diapositivas-4-6": {
		etiqueta: "UABC · Unidad 1.5 · diapositivas 4 y 6",
		detalle: "Enunciado del problema: problema, afectados, resultados y características.",
	},
	"uabc-diapositiva-8": {
		etiqueta: "UABC · Unidad 1.5 · diapositiva 8",
		detalle: "Ejemplo terminado de UCS: Autenticar usuario.",
	},
	"uabc-diapositivas-9-10": {
		etiqueta: "UABC · Unidad 1.5 · diapositivas 9 y 10",
		detalle: "Ejemplo terminado de UCS CRUD: Mantener información del docente.",
	},
	"uabc-diapositivas-3-5-13": {
		etiqueta: "UABC · Unidad 1.5 · diapositivas 3, 5 y 13",
		detalle: "Cadena de trazabilidad de necesidad a caso de prueba.",
	},
};
