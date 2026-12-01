export type Artefacto = {
	id: string;
	titulo: string;
	descripcion: string;
	apoyo?: boolean;
};

export const recorrido: Artefacto[] = [
	{
		id: "documento-vision",
		titulo: "Documento de Visión",
		descripcion: "El acuerdo inicial sobre el problema, los afectados y el alcance.",
	},
	{
		id: "diagrama-casos-de-uso",
		titulo: "Diagrama de casos de uso",
		descripcion: "Los servicios del sistema vistos desde fuera, con sus actores.",
	},
	{
		id: "ucs",
		titulo: "Especificación de Caso de Uso",
		descripcion: "Cada caso de uso convertido en flujos verificables.",
	},
	{
		id: "modelo-dominio",
		titulo: "Modelo de dominio",
		descripcion: "Los conceptos del problema y sus relaciones.",
	},
	{
		id: "secuencias-analisis",
		titulo: "Secuencias de análisis",
		descripcion: "La realización de un caso de uso sin decidir tecnología.",
	},
	{
		id: "diagrama-estados",
		titulo: "Diagrama de estados",
		descripcion: "El ciclo de vida de las clases que cambian de estado.",
	},
	{
		id: "diagrama-paquetes",
		titulo: "Diagrama de paquetes",
		descripcion: "La agrupación del sistema por servicios y dependencias.",
	},
	{
		id: "diseno-dds-ddc",
		titulo: "Secuencias y clases de diseño",
		descripcion: "El análisis llevado a entidades, firmas y base de datos.",
	},
	{
		id: "diagrama-despliegue",
		titulo: "Diagrama de despliegue",
		descripcion: "La ubicación física de los componentes del sistema.",
	},
	{
		id: "glosario",
		titulo: "Glosario",
		descripcion: "Los términos del dominio definidos una sola vez.",
		apoyo: true,
	},
	{
		id: "especificacion-suplementaria",
		titulo: "Especificación suplementaria",
		descripcion: "Los requisitos no funcionales con criterios verificables.",
		apoyo: true,
	},
];
