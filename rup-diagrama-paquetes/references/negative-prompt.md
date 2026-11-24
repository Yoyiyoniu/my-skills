# Negative prompt: diagrama de paquetes

Carga este archivo antes de escribir. Los niveles de control significan:

- **Error:** el script no genera.
- **Aviso:** el script lo señala.
- **Bloquea:** impide la versión final.
- **Manual:** lo revisas tú.

```text
NO dejes una clase del modelo de análisis fuera de los paquetes.
NO inventes clases: salen del modelo de dominio y de los DC.
NO pongas una clase en dos paquetes.
NO dejes un paquete sin su nota de clases.
NO dibujes las clases como cajas dentro del paquete: van en la nota.
NO agrupes por capa (todas las pantallas juntas) si el usuario pidió agrupar por servicio.
NO uses flechas sólidas ni dependencias sin estereotipo: «import» o «access».
NO dejes una dependencia sin decir qué clases la justifican.
NO cites como justificación una clase privada del destino.
NO dejes ciclos entre paquetes; si aparece uno, pregunta cómo romperlo.
NO pongas clases dentro de un sistema externo.
NO dibujes un sistema externo dentro del paquete del sistema.
NO elijas la agrupación sin presentarla antes al usuario.
NO llames a un paquete "Paquete X", "Varios" o "Utilidades": nombra el servicio.
```

| Prohibición | Control | Regla |
|---|---|---|
| Paquete sin clases | Error | K13 |
| Clase en dos paquetes | Error | K16 |
| Visibilidad distinta de +, # o - | Error | K6 |
| Tipo distinto de import o access | Error | K7, K8 |
| Dependencia a un paquete que no existe | Error | K9 |
| Dependencia sin clases que la justifiquen | Error | K11 |
| Clase citada ausente o privada en el destino | Error | K6, K11 |
| Ciclo entre paquetes | Error | K15 |
| Clase de las fuentes sin paquete | Bloquea | K1 |
| Clase que no está en ninguna fuente | Bloquea | K1 |
| JSON sin fuentes | Aviso | K1 |
| Más de la mitad de dependencias, con 4 paquetes o más | Aviso | K12 |
| En un `.puml`: paquete sin nota, flecha sin estereotipo, ciclo, clase repetida, externo con clases | Error | K13, K7, K15, K16, K17 |
| En un `.puml`: clase sin visibilidad | Aviso | K6 |
| Paquete que no agrupa un mismo servicio | Manual | K2, K3 |
| Nombre de paquete genérico | Manual | K5 |
| «import» donde bastaba «access», o al revés | Manual | K7, K8 |
