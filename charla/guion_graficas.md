# Guion de gráficas: cómo leer cada figura

Para cada figura: qué está en cada eje, qué es cada curva o barra, dónde mirar (mínimos, máximos, cruces) y la conclusión en una frase. Las figuras están en `figuras/` y salen de `charla_fz.ipynb`.

Convenciones de toda la charla:

- **Colores:** azul = el modelo o el score que funciona (t de Student, HS, FZ0); naranja = el ES o el modelo Normal; gris = la referencia (normal, score ingenuo, pérdida realizada); rojo = la verdad o lo que se debe mirar.
- **Unidades:** pérdidas en % del valor del portafolio, positivas = se pierde.
- **Scores:** menor es mejor, siempre.

---

## Figura 1 · El modelo mínimo (diapositiva 2, §1)

- **Eje x:** pérdida diaria L en %. A la derecha están las pérdidas, a la izquierda las ganancias.
- **Eje y:** densidad de probabilidad. Se lee como "qué tan frecuente es esa pérdida"; el área bajo la curva es 1.
- **Curva azul:** la t de Student con 4 grados de libertad y volatilidad de 1 %.
- **Curva gris punteada:** una normal con la misma volatilidad.
- **Línea roja vertical:** el VaR, 1,96 %. A su derecha queda el 2,5 % de probabilidad (área sombreada).
- **Línea naranja vertical:** el ES, 2,82 %. Es la pérdida promedio dentro del área sombreada, por eso queda a la derecha del VaR.
- **Dónde mirar:**
  - En el centro, la t es más alta y angosta que la normal: más días tranquilos.
  - Pasado ±2,5, la azul queda por encima de la gris: la t tiene colas más pesadas, con más días extremos que la normal.
- **Conclusión:** el VaR dice dónde empieza la cola; el ES, qué tan profunda es en promedio.

## Figura 2 · Pinball loss (diapositiva 4, §2)

- **Eje x:** el VaR que reporta el pronosticador, v, en %.
- **Eje y:** pinball loss (score; menor es mejor).
- **Curva azul:** score esperado exacto, calculado con la distribución verdadera.
- **Curva gris:** score promedio en 2.500 días simulados. Es lo que vería un regulador con 10 años de datos.
- **Línea roja punteada:** el VaR verdadero, 1,96 %.
- **Dónde mirar:**
  - Las dos curvas tienen forma de U y su mínimo cae sobre la línea roja (la gris, en 1,93).
  - La U es asimétrica: sube más rápido hacia la izquierda, así que subreportar el VaR cuesta más que sobrerreportarlo.
  - Que la gris quede por debajo de la azul no importa: solo importa dónde está el mínimo.
- **Conclusión:** reportar el VaR verdadero minimiza el score, así que el VaR es elicitable.

## Figura 3 · El ES solo no es elicitable (diapositiva 5, §3)

**Panel izquierdo: acciones y crédito, mismo ES y distinto VaR.**

- **Eje x:** λ, el peso de la mesa de crédito en la mezcla. 0 = solo acciones, 1 = solo crédito.
- **Eje y:** ES de la mezcla, en %.
- **Línea punteada:** el ES de cada mesa por separado, 2,34 %.
- **Curva naranja:** el ES verdadero de la mezcla.
- **Dónde mirar:**
  - En los extremos la curva toca 2,34; en cualquier punto intermedio queda por encima.
  - En 50/50 vale 2,54. El máximo, cerca de 2,66, está hacia λ ≈ 0,9.
  - Al final la curva cae de golpe hasta 2,34: con casi todo el peso en crédito, la mezcla ya se parece a la mesa de crédito sola.
- **Conclusión:** si el ES fuera elicitable, la curva sería plana en 2,34. No lo es.

**Panel derecho: mismo VaR y mismo ES.**

- **Ejes:** iguales que en el panel izquierdo. Aquí la mezcla es entre acciones y una t de Student ajustada para tener el mismo VaR y el mismo ES.
- **Líneas:** la azul es el VaR de la mezcla (1,96) y la naranja, el ES de la mezcla (2,34).
- **Dónde mirar:** las dos líneas son planas.
- **Conclusión:** cuando coincide también el VaR, la mezcla conserva el par. Es el adelanto del teorema.

## Figura 4a · La varianza sola no es elicitable (diapositiva 6, §4)

- **Eje x:** λ, la probabilidad de que el rendimiento salga del fondo B. 0 = siempre A; 1 = siempre B.
- **Eje y:** varianza del caso de la moneda, en %².
- **Línea punteada:** 225, la varianza de A y de B.
- **Curva naranja:** la varianza verdadera del caso de la moneda, 225 + λ(1 − λ)·400.
- **Dónde mirar:**
  - Una parábola invertida que toca 225 solo en λ = 0 y λ = 1.
  - El máximo está en λ = 0,5 y vale 325 (punto rojo). Los 100 de diferencia son la incertidumbre sobre el centro, 0 o 20.
- **Conclusión:** la verdad de la mezcla (325) no es el promedio de las verdades (225). Una regla consistente premiaría 225 en la mezcla, así que no existe.

## Figura 4b · Con el par sí funciona (diapositiva 7, §4)

- **Eje x:** media E[Y], en %.
- **Eje y:** media del cuadrado E[Y²], en %².
- **Puntos azules:** A = (0, 225) y B = (20, 625), el reporte honesto de cada fondo.
- **Recta azul:** todos los casos de la moneda, desde λ = 0 (A) hasta λ = 1 (B).
- **Punto rojo:** la moneda 50/50, (10, 425), justo en la mitad de la recta.
- **Curva punteada:** todas las distribuciones con varianza 225 (E[Y²] = 225 + E[Y]²). Es una parábola.
- **Dónde mirar:**
  - La recta y la parábola solo se tocan en A y en B. Entre ellos, la recta queda por encima: la mezcla se sale del conjunto "varianza 225".
  - En cambio, el par de la mezcla es exactamente el promedio de los pares.
  - La distancia vertical entre la recta y la parábola en x = 10 es 425 − 325 = 100, los mismos 100 de la figura anterior.
- **Conclusión:** en las coordenadas correctas, las mezclas son rectas y el promedio de los mejores reportes es el mejor reporte.

## Figura 5 · Rockafellar–Uryasev (diapositiva 8, §5)

**Panel izquierdo: t de Student.**

- **Eje x:** v, un umbral candidato o "colchón de capital", en %.
- **Eje y:** el costo v + E[(L − v)₊]/α, en %.
- **Curva azul:** ese costo para cada v.
- **Punto rojo:** el mínimo. Su posición horizontal es el VaR (1,96) y su altura, el ES (2,82).
- **Dónde mirar:**
  - A la izquierda el costo explota: con un colchón chico, el faltante esperado es enorme.
  - A la derecha crece casi con pendiente 1: sobra colchón y se paga por él.
- **Conclusión:** el VaR es el argumento del mínimo y el ES es su valor.

**Panel derecho: acciones, crédito y mezcla 50/50.**

- **Ejes:** iguales que en el panel izquierdo.
- **Curvas:**
  - azul = acciones, con mínimo en v = 1,96 y altura 2,34;
  - gris = crédito, con mínimo en v = −0,10 y la misma altura, 2,34. Tiene forma quebrada porque la distribución es discreta: un bono que paga o incumple;
  - naranja = mezcla 50/50, que es el promedio punto a punto de las otras dos.
- **Línea punteada:** 2,34, la altura de ambos mínimos.
- **Dónde mirar:**
  - Los mínimos azul y gris están en puntos distintos del eje x.
  - El mínimo de la naranja (≈ 2,54, cerca de v = 1,9) queda por encima de la punteada: el mínimo del promedio supera al promedio de los mínimos.
  - A la derecha de 3 las tres curvas coinciden.
- **Conclusión:** el ES de una mezcla sube porque los mínimos no están en el mismo VaR. Si lo estuvieran, no subiría.

## Figura 6 · Superficie de FZ0 (diapositiva 9, §6)

- **Eje x:** VaR reportado v, en %.
- **Eje y:** ES reportado e, en %.
- **Curvas de nivel:** puntos con el mismo score esperado, como en un mapa topográfico. Los colores claros (amarillo y verde, abajo a la izquierda) son score alto; los oscuros (morado, al centro) son score bajo.
- **Estrella roja:** el reporte honesto (1,96; 2,82), el fondo del valle.
- **Línea punteada:** A(v), el mejor ES para cada VaR. Es la curva de Rockafellar–Uryasev de la figura 5 vista desde arriba, y pasa por la estrella.
- **Dónde mirar:**
  - Hay un único valle, con la estrella al fondo.
  - Las curvas se amontonan abajo a la izquierda: subreportar ambos a la vez se castiga rápido.
  - Abajo a la derecha las curvas se cortan porque esa zona (e < v) no se evalúa: el ES nunca es menor que el VaR.
- **Conclusión:** FZ0 tiene un único mínimo, justo en el par verdadero.

## Figura 7 · Descomposición del error (diapositiva 10, §7)

- **Eje x:** seis reportes: el honesto y cinco distorsionados.
- **Eje y:** cuánto aumenta el score esperado respecto al honesto.
- **Barras apiladas:** azul = error de VaR, naranja = error de ES. La altura total es el aumento total.
- **Dónde mirar:**
  - El honesto tiene altura cero.
  - Las distorsiones del VaR solo tienen azul; las del ES, solo naranja.
  - VaR −20 % (0,050) cuesta más que VaR +20 % (0,032); lo mismo pasa con el ES (0,027 frente a 0,016). Subreportar cuesta más.
  - "Ambos −20 %" apila las dos partes: 0,062 + 0,027 = 0,089. Su parte azul es más alta que la de "VaR −20 %" sola, porque el error de VaR se divide por un ES más bajo.
- **Conclusión:** los dos errores son no negativos y no se compensan.

## Figura 8 · Principio de Osband (diapositiva 11, §8)

- **Eje x:** h·V̄, el valor que predice la fórmula (función de identificación por la matriz h).
- **Eje y:** la derivada numérica del score esperado.
- **Paneles:** izquierdo = derivada respecto a v; derecho = derivada respecto a e.
- **Puntos:** 40 reportes al azar alrededor de la verdad.
- **Línea punteada:** la diagonal y = x.
- **Dónde mirar:**
  - Todos los puntos caen sobre la diagonal; la diferencia máxima es 6·10⁻⁹.
  - Los puntos con valor 0 en ambos ejes son reportes cerca de la verdad, donde se cumplen las condiciones de primer orden.
- **Conclusión:** el gradiente de FZ0 es exactamente h·V̄, lo que predice el Teorema 3.2.

## Figura 9 · Ingenuo frente a FZ0 (diapositiva 12, §9)

- **Eje x (ambos paneles):** VaR reportado dividido por el VaR verdadero. 1 = honesto; 2 = el doble.
- **Eje y:** score esperado de cada regla. Las escalas son distintas y no se comparan entre paneles.
- **Línea roja punteada:** el VaR honesto (x = 1).
- **Dónde mirar:**
  - *Panel izquierdo, ingenuo:* la curva baja siempre. No tiene mínimo en 1; el mejor reporte sería un VaR infinito.
  - *Panel derecho, FZ0:* forma de U con el mínimo exactamente en 1.
- **Conclusión:** el score ingenuo premia al que infla el VaR; FZ0 premia al honesto.

## Figura 10 · Un año de datos (diapositiva 13, §9)

- **Eje x:** tres comparaciones del honesto contra un reporte distorsionado.
- **Eje y:** % de los 4.000 años simulados (250 días cada uno) en que el honesto obtiene mejor score.
- **Barras:** azul = FZ0, gris = ingenuo.
- **Línea punteada en 50 %:** el azar. Una barra cerca de 50 significa que la regla no distingue en un año.
- **Dónde mirar:**
  - Con FZ0 las tres barras pasan del 50 %: 65 %, 78 % y 91 %.
  - ES −20 % es lo más difícil de detectar: el honesto pierde uno de cada tres años.
  - El ingenuo parece ganar en las dos primeras comparaciones, pero contra VaR +40 % el honesto gana el 0 % de los años: el que infla gana siempre.
- **Conclusión:** FZ0 premia al honesto en promedio, pero con un año de datos hace falta una prueba formal.

## Figura 11 · Backtesting de SPY (diapositiva 14, §10)

**Panel izquierdo: Kupiec, cobertura incondicional.**

- **Eje x:** modelo y nivel de confianza (HS o Normal, 95 % o 99 %).
- **Eje y:** tasa de excepciones observada en 2016–2025, en %.
- **Rayas negras:** la tasa esperada (5 % o 1 %).
- **Etiquetas:** valor p de Kupiec. Si p < 0,05, se rechaza que la tasa sea la correcta.
- **Dónde mirar:**
  - Al 95 % las dos barras tocan la raya: HS 4,97 % (p = 0,95) y Normal 5,09 % (p = 0,83). Kupiec no los distingue.
  - Al 99 % los dos fallan, la Normal por mucho: 2,8 % frente al 1 % esperado.

**Panel derecho: Christoffersen, independencia.**

- **Eje y:** probabilidad de excepción mañana, en %.
- **Barras:** gris = después de un día sin excepción (π₀₁); roja = después de un día con excepción (π₁₁).
- **Dónde mirar:** las rojas están entre 12 % y 16 % y las grises entre 1,5 % y 4,5 %, con p ≈ 0 en los cuatro casos.
- **Conclusión:** las excepciones llegan en racha, en las crisis. Ningún modelo pasa la independencia, y el backtesting del VaR no elige entre los dos.

## Figura 12 · Ranking con FZ0 (diapositiva 15, §10)

- **Eje x:** nivel de confianza (95 % o 99 %).
- **Eje y:** FZ0 promedio fuera de muestra (menor es mejor).
- **Barras:** azul = HS, naranja = Normal.
- **Etiquetas:** estadístico de Diebold-Mariano y su valor p. DM negativo significa que HS tiene menor score.
- **Dónde mirar:**
  - En ambos niveles la azul es más baja.
  - Al 95 % la diferencia es chica a la vista pero significativa (DM = −2,50, p = 0,012). Al 99 % es grande (DM = −2,78, p = 0,005).
  - Que las barras del 99 % sean más altas que las del 95 % no se compara: son colas distintas.
- **Conclusión:** el score conjunto sí separa a los modelos, y gana HS.

## Figura 13 · Severidad de la cola (diapositiva 15, §10)

- **Eje x:** modelo y nivel de confianza.
- **Eje y:** % del valor del portafolio.
- **Barras:** gris = pérdida media realizada en los días con excepción; color = ES promedio que el modelo reportó esos mismos días (azul HS, naranja Normal).
- **Etiquetas:** el cociente entre la barra gris y la de color. 1,00 sería un ES perfecto.
- **Dónde mirar:**
  - HS se queda corto un 6 % a 11 % (×1,06 y ×1,11).
  - La Normal se queda corta casi un 40 % (×1,40 y ×1,39).
  - Al 95 % la pérdida gris es casi igual en los dos modelos (≈ 2,7); lo que cambia es cuánto ES se había reportado.
- **Conclusión:** la Normal subestima la profundidad de la cola. El backtesting del VaR no lo ve; FZ0 sí, y por eso la castiga.
