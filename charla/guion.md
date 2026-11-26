# Guion: Fissler y Ziegel (2016) en 45 minutos

**Material:** `FZ2016_charla.pptx` (17 diapositivas) y `charla_fz.ipynb` (secciones §1 a §10).
**Dinámica:** cada diapositiva enuncia un argumento formal; la franja "En el código" indica qué sección del notebook lo aterriza. Si hay tiempo, se ejecuta la celda en vivo; si no, basta la figura de la diapositiva, que sale de esa misma celda.
**Hilo de toda la charla:** el ES no se puede evaluar solo porque *es el valor de un mínimo*; el VaR es *dónde se alcanza ese mínimo*. Reportar ambos resuelve el problema.

| Bloque | Diapositivas | Código | Minutos | Acumulado |
|---|---|---|---|---|
| 0. Recap: lo anterior a FZ | 1–5 | §1–§3 | 5 | 5 |
| 1. Subir de dimensión: la varianza | 6–7 | §4 | 6 | 11 |
| 2. La idea central: argumento y valor del mínimo | 8 | §5 | 5 | 16 |
| 3. El teorema y FZ0 | 9 | §6 | 5 | 21 |
| 4. Idea de la prueba | 10 | §7 | 4 | 25 |
| 5. Principio de Osband | 11 | §8 | 4 | 29 |
| 6. Incentivos y muestra finita | 12–13 | §9 | 6 | 35 |
| 7. Aplicación SPY | 14–15 | §10 | 7 | 42 |
| 8. Cierre | 16–17 | — | 3 | 45 |

---

## 0. Recap: lo anterior a FZ (5 min · diapositivas 1–5)

**Lógica:** problema → notación → definición → el VaR sí → el ES no.

1. **El problema (diap. 2).**
   - Cada día un banco pronostica el riesgo de mañana y después ve *una sola* pérdida. Con una observación no se puede decir si el pronóstico "acertó".
   - El VaR es un umbral ("¿cuánto puedo perder en un día malo?"); el ES es la severidad ("si el día es peor que el VaR, ¿cuánto pierdo en promedio?").
   - Basilea pasó del VaR al ES al 97,5 % porque el VaR no ve lo que hay más allá del umbral.
   - **Pregunta de la charla:** ¿con qué regla se compara a dos bancos que reportan VaR y ES?
   - *Código §1:* el modelo mínimo de toda la charla es una pérdida diaria $t$ de Student con 4 grados de libertad (colas pesadas, el ejemplo de libro) y volatilidad de 1 %, con $\alpha = 2{,}5\,\%$. VaR = 1,96 %, ES = 2,82 %.

2. **Notación (diap. 3).** Leer la tabla de arriba abajo, sin detenerse:
   - $L$ es la pérdida (positiva = se pierde), $F$ el modelo en el que cree quien pronostica y $\alpha$ la probabilidad de cola.
   - VaR y ES son dos números que resumen $F$: dos *funcionales* $T(F)$.
   - $(v, e)$ es el reporte; $S(x, L)$ el score (menor es mejor) y $\bar S(x, F)$ su promedio de largo plazo.
   - Advertencia de signos: el paper trabaja con rendimientos $Y = -L$, así que su reporte es $x = (-v, -e)$.

3. **Elicitabilidad y el VaR (diap. 4).**
   - *Score consistente:* si creo en $F$, reportar $T(F)$ minimiza el score esperado. *Reporte honesto* = reportar el $T(F)$ de mi propio modelo.
   - *Elicitable:* existe un score estrictamente consistente. Es la condición para que ordenar modelos por su score promedio tenga sentido: si no, se puede ganar mintiendo.
   - El VaR lo es: la pinball loss tiene derivada $\alpha - P(L > v)$, que se anula justo en el VaR.
   - *Código §2:* con 2.500 días simulados, el mínimo del promedio ya cae en 1,93 % (el valor exacto es 1,96 %).

4. **El ES no lo es (diap. 5).**
   - *Mezcla:* creer en $F_0$ con probabilidad $1-\lambda$ y en $F_1$ con $\lambda$. El score esperado es lineal en esa mezcla.
   - Argumento en una línea: si $t$ es el mejor reporte bajo $F_0$ y bajo $F_1$, también lo es bajo cualquier mezcla. Entonces, un funcional elicitable debe *conservarse bajo mezclas* (conjuntos de nivel convexos).
   - *Código §3, la historia:* una mesa de acciones (pérdida normal) y una de crédito (un bono con 2 % de probabilidad de incumplimiento) tienen el mismo ES, 2,34 %. Un jefe de riesgo que les cree 50/50 debería reportar también 2,34 % si el ES fuera elicitable. No: su ES es 2,54 %.
   - **Dato para el público:** el VaR de la mesa de crédito es −0,10 % (una ganancia). El VaR al 97,5 % no ve un incumplimiento del 2 %. Por eso Basilea migró al ES.
   - *Frase puente:* "Hasta aquí, lo conocido antes de 2016. La pregunta de Fissler y Ziegel es qué le falta al ES."

## 1. Subir de dimensión: la varianza (6 min · diapositivas 6–7)

**Lógica:** un funcional que no es elicitable puede ser función de un vector que sí lo es. Se muestra con la varianza antes de pasar al ES.

**Diapositiva 6: la varianza sola no es elicitable.**

- **Aquí no se estima nada.** Es un experimento mental, una prueba por contradicción. Conviene decirlo de entrada para que nadie busque datos.
- Definiciones, en voz alta:
  - *Pronosticador:* cree una distribución $F$ y anuncia un número, su **reporte**.
  - *Juez:* lo califica con una regla $S$ (menor es mejor).
  - *Honesto:* anunciar la varianza verdadera de $F$.
  - Pregunta: ¿existe una regla $S$ con la que, crea lo que crea, al pronosticador siempre le convenga ser honesto?
- La prueba en siete pasos:
  1. Supongo que esa regla $S$ existe.
  2. Fondo A: media 0 %, volatilidad 15 %. Fondo B: media 20 %, volatilidad 15 %. Los dos tienen varianza 225.
  3. Si el pronosticador cree en A, le conviene anunciar 225. Si cree en B, también 225.
  4. Ahora el caso de la moneda, que escojo yo: cara, el rendimiento sale completo de A; sello, de B. **No es un portafolio**: no se mezclan rendimientos, se sortea de dónde sale. El 50 % lo fijo yo; no se estima.
  5. La varianza verdadera del caso de la moneda es 325 = 225 + 100. Los 100 salen de no saber si el centro está en 0 o en 20 (la mitad de la distancia, 10, al cuadrado).
  6. Pero el puntaje esperado del caso de la moneda es ½ (puntaje bajo A) + ½ (puntaje bajo B). Cada mitad se minimiza en 225, así que la suma también: le conviene anunciar 225.
  7. Contradicción: la regla debía premiar 325 y premia 225. La regla no existe y la varianza no es elicitable.
- *Código §4:* para cualquier probabilidad $\lambda$ de la moneda, $\mathrm{Var}(F_\lambda) = 225 + \lambda(1-\lambda)\cdot 400$, mayor que 225 salvo en los extremos. La figura es esa parábola con el máximo de 325 en 50/50.

**Diapositiva 7: con el par sí funciona.**

- Cambia el reporte: dos números, (media, media del cuadrado).
- Caso A: lo mejor es reportar (0, 225). Caso B: (20, 625).
- Caso de la moneda: la verdad es (10, 425), exactamente el promedio de los dos. El paso 6 ya no choca con el paso 5: el promedio de los mejores reportes *es* el mejor reporte. No hay contradicción.
- Una regla que existe: $S(x_1, x_2, y) = (x_1 - y)^2 + (x_2 - y^2)^2$. Cada componente es una media y se evalúa con error cuadrático.
- La varianza sale del par: 425 − 10² = 325.
- Definición: $T$ es **$k$-elicitable** si existe una regla estrictamente consistente para un reporte de $k$ números.
- *Código §4:* en el plano (media, media del cuadrado), los casos de la moneda van en línea recta entre A y B; las distribuciones con varianza 225 forman una parábola. La recta se sale de la parábola: por eso la varianza falla y el par no.
- *Frase puente:* "El ES tiene la misma estructura. La pregunta es cuál es su compañero. Spoiler: el VaR."

## 2. La idea central (5 min · diapositiva 8)

**Lógica:** el ES es el *valor* de un mínimo y el VaR es su *argumento*. Este bloque explica por qué el ES solo falla y por qué el par funciona.

- Rockafellar y Uryasev: $\mathrm{ES}_\alpha = \min_v \{ v + E[(L-v)_+]/\alpha \}$, y el mínimo se alcanza en $v = \mathrm{VaR}_\alpha$.
- Intuición financiera: $v$ es un colchón de capital y $E[(L-v)_+]/\alpha$ lo que falta cuando el colchón no alcanza. El colchón óptimo es el VaR; el costo total óptimo es el ES.
- El objetivo es lineal en $F$. Entonces el ES de una mezcla es *el mínimo de un promedio*, que es mayor o igual que *el promedio de los mínimos*: el ES es cóncavo en las mezclas.
- La igualdad solo se da si las dos distribuciones tienen el mínimo en el mismo punto, es decir, **el mismo VaR**.
- *Código §5:* la curva de acciones tiene su mínimo en 1,96 % y la de crédito en −0,10 %. El promedio de las dos curvas tiene un mínimo más alto (2,54 %). Es el contraejemplo de la diapositiva 5 visto por dentro, con la misma lógica que la varianza: la verdad de la mezcla queda por encima del promedio de las verdades.
- *Frase puente:* "Si además del ES se reporta dónde está el mínimo, el VaR, la mezcla ya no rompe nada. Eso es lo que formaliza el teorema."

## 3. El teorema y FZ0 (5 min · diapositiva 9)

**Lógica:** enunciado formal → miembro concreto → lectura económica de cada término.

- **Corolario 5.5:** la familia $S(x_1, x_2, y)$ es estrictamente consistente para (VaR, ES) si $G_1$ es creciente y $\mathcal{G}_2$ es estrictamente creciente y convexa. Está en la notación del paper (rendimientos); no hace falta leerla entera, basta señalar las dos condiciones.
- **FZ0** (Patton, Ziegel y Chen, 2019): $G_1 = 0$ y $\mathcal{G}_2 = -\ln(-x_2)$. En pérdidas:
  - $\dfrac{\mathbf{1}\{L>v\}(L-v)}{\alpha e}$: cada exceso sobre el VaR se cobra *en proporción al ES reportado*. Un ES bajo hace caro cada día malo.
  - $\dfrac{v}{e} + \ln e$: cobra un poco *todos los días* por reportar un ES alto.
  - El ES óptimo equilibra: lo bastante alto para cubrir los excesos, y no más.
- *Código §6:* la superficie del score esperado tiene un único mínimo en (1,96; 2,82). La línea punteada es el mejor ES para cada VaR, $A(v)$: la misma curva de Rockafellar–Uryasev.

## 4. Idea de la prueba (4 min · diapositiva 10)

**Lógica:** el error total se divide en dos errores no negativos que no se compensan.

- $\bar S(v,e) - \bar S(v^*,e^*) = \underbrace{[A(v) - A(v^*)]/e}_{\text{error de VaR}} + \underbrace{e^*/e - 1 - \ln(e^*/e)}_{\text{error de ES}}$.
- El error de VaR es una pinball loss reescalada: equivocarse de umbral siempre cuesta.
- El error de ES es una divergencia de Bregman: equivocarse de severidad siempre cuesta.
- Los dos son cero solo en el reporte honesto: eso *es* la consistencia estricta. En el paper corresponden a $R_1 + R_2$.
- *Código §7:* subreportar el VaR un 20 % cuesta 0,050; subreportar el ES un 20 %, 0,027; ambos, 0,089. La suma cuadra exacto con el cálculo directo.
- *Lectura:* el VaR fija **qué es cola**; el ES mide **cuánto duele**. Cada error se paga por separado.

## 5. Principio de Osband (4 min · diapositiva 11)

**Lógica:** los scores consistentes no se adivinan; se derivan de las condiciones de momento.

- *Función de identificación* $V$: su valor esperado es cero solo en la verdad. Son las condiciones de momento de GMM.
  - $V_1 = \mathbf{1}\{L \le v\} - (1-\alpha)$ fija el cuantil.
  - $V_2 = e - v - (L-v)_+/\alpha$ fija la severidad dado el cuantil.
- **Teorema 3.2:** $\nabla \bar S = h(x)\,\bar V$. Las condiciones de primer orden de *cualquier* score consistente son combinaciones de esos momentos.
- Para FZ0 se deriva en una línea: $h = \mathrm{diag}(1/(\alpha e),\, 1/e^2)$.
- Por qué importa: la simetría de las segundas derivadas restringe $h$, y de ahí sale la familia completa del Corolario 5.5.
- *Código §8:* en 40 reportes al azar, el gradiente numérico coincide con $h\bar V$ (diferencia máxima de $6\cdot 10^{-9}$).

## 6. Incentivos y muestra finita (6 min · diapositivas 12–13)

**Lógica:** sin consistencia, el ranking premia a quien manipula; con consistencia, premia al honesto en promedio, pero hace falta muestra.

- *Score ingenuo:* error cuadrático del ES solo en los días con excepción. Parece razonable.
- *Reporte distorsionado:* VaR o ES distintos de los del modelo en que uno cree.
- *Código §9:* con el score ingenuo, inflar el VaR siempre baja el puntaje (menos excepciones, menos castigo): el mejor reporte es un VaR infinito. Con FZ0, el mínimo está en el VaR verdadero.
- *Un año de datos (diap. 13):* en 4.000 años simulados de 250 días:
  - con el score ingenuo, quien infla el VaR un 40 % gana el **100 %** de los años;
  - con FZ0, el honesto gana el 91 % frente a VaR +40 %, el 78 % frente a VaR −20 % y solo el 65 % frente a ES −20 %.
- *Mensaje:* la consistencia es una propiedad en esperanza. Con datos finitos hace falta una prueba formal: Diebold-Mariano.

## 7. Aplicación SPY (7 min · diapositivas 14–15)

**Lógica:** el backtesting del VaR no separa los modelos; el score conjunto sí, y la razón está en el ES.

- Datos: SPY diario 2010–2025, evaluación fuera de muestra 2016–2025 (2.514 días), $\alpha$ = 5 % y 1 %.
- Modelos con ventana móvil de 500 días: **HS** (simulación histórica) y **Normal** (media y desviación de la ventana).
- *Backtesting (diap. 14):* al 95 % ambos aciertan la tasa de excepciones (4,97 % y 5,09 %). Con Kupiec no se distinguen. Ninguno pasa la prueba de independencia: las excepciones se agrupan en las crisis.
- *Ranking (diap. 15):* Diebold-Mariano sobre la diferencia de FZ0. HS gana al 95 % (p = 0,012) y al 99 % (p = 0,005).
- La razón: cuando el VaR normal se supera, la pérdida media es un 40 % mayor que su ES. Lo que el backtesting del VaR no veía, FZ0 lo ve.

## 8. Cierre (3 min · diapositivas 16–17)

1. El ES solo no se puede puntuar: es un mínimo de funciones lineales.
2. Junto al VaR, sí: el VaR fija qué es cola y el ES cuánto duele. FZ0 cobra cada error por separado y premia al reporte honesto.
3. En SPY, FZ0 separa dos modelos que el backtesting del VaR deja empatados.

**Advertencia final:** un score consistente *ordena* modelos; no dice si alguno está bien calibrado. Backtesting y ranking se complementan.

---

## Preguntas probables

- **¿Entonces el ES no se puede estimar?** Sí se puede estimar y pronosticar. Lo que no se puede es *evaluar pronósticos de ES solos* con un score consistente.
- **¿Por qué FZ0 y no otro miembro de la familia?** Es homogéneo de grado cero: el ranking no depende de medir en porcentaje o en fracción. En el notebook principal, otro miembro ($G_1(x) = x$) da el mismo orden.
- **¿Basilea usa FZ0?** No. Basilea usa el ES para capital y backtesting del VaR para validar. FZ0 es una herramienta para comparar modelos, complementaria.
- **¿Y si los dos modelos están mal?** El score elige el *menos malo* en el sentido del par (VaR, ES). Distintos scores consistentes pueden ordenar distinto a dos modelos mal especificados.
- **¿Qué pasa con otras medidas de riesgo espectrales?** El paper muestra que, si tienen soporte finito, se vuelven elicitables al agregar los cuantiles correctos. El par (VaR, ES) es el caso más simple.
