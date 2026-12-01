import { defineCollection } from "astro:content";
import { z } from "astro/zod";
import { glob } from "astro/loaders";

const diagrama = z.object({
	titulo: z.string(),
	archivo: z.string(),
	descripcion: z.string().optional(),
});

const adjunto = z.object({
	archivo: z.string(),
	nombre: z.string(),
	origen: z.string(),
	fuente: z.string().optional(),
	aviso: z.string().optional(),
});

const ejemplo = z.object({
	titulo: z.string(),
	archivo: z.string(),
	origen: z.string(),
	imagen: z.string().optional(),
	ancho: z.number().optional(),
	alto: z.number().optional(),
	diagrama: z.string().optional(),
	porQue: z.array(z.string()).default([]),
});

const rup = defineCollection({
	loader: glob({ pattern: "**/*.md", base: "./src/content/rup" }),
	schema: z.object({
		titulo: z.string(),
		subtitulo: z.string(),
		resumen: z.string(),
		papel: z.string(),
		ejemplo: ejemplo.optional(),
		fuentes: z.array(z.string()).default([]),
		diagramas: z.array(diagrama).default([]),
		adjuntos: z.array(adjunto).default([]),
	}),
});

export const collections = { rup };
