# product-pick — Rúbrica

Este archivo se carga SOLO cuando el skill `product-pick` se invoca.

Cada criterio: score 0-10 según guidance. El modelo usa su juicio; no es necesario citar línea por línea de evidencia en el output al usuario, pero internamente el razonamiento debe ser defendible si el usuario pregunta.

---

## 1. Value for money — Peso 35%

Specs/features relevantes por dólar, **normalizado contra el set de comparación**. Este es el criterio dominante. El dólar que cuenta es el **costo puesto en la casa del usuario** (precio + flete o envío local, ver `envio.md`), no el precio de la página.

Procedimiento:
1. Identificar la métrica base relevante al producto:
   - Cafetera/jarra: precio por taza de capacidad.
   - SSD/RAM/disco: precio por GB.
   - Batería externa / pila: precio por mAh o Wh.
   - Bombillo / linterna: precio por lumen.
   - Audífonos: precio por feature-set (ANC + driver size + bluetooth gen).
   - Sartén / olla: precio por pulgada cuadrada o litro.
   - Multipack / consumibles: precio por unidad.
   - General: precio absoluto vs feature delta tangible.
2. Calcular esa métrica para cada producto del set.
3. Score relativo dentro del set: el mejor = 9-10, el peor = 3-4 según gap.

Guidance:
- **9-10:** Mejor o muy cerca del mejor en métrica base. Specs equivalentes o superiores al promedio.
- **7-8:** Por encima del promedio del set en value pero no líder.
- **5-6:** Promedio.
- **3-4:** Cobra premium sin justificar features extra.
- **0-2:** Outlier caro sin justificación detectable.

Ejemplos:
- Cafetera 12 cups a $40 vs 10 cups a $50 (mismo brand, mismo rating) → 12c gana 9, 10c gana 4.
- Audífonos $150 con ANC + BT 5.3 vs $130 sin ANC con BT 5.0 → $150 gana 8 (ANC justifica), $130 gana 5.
- SSD 1TB NVMe a $80 vs 1TB NVMe a $110 con specs equivalentes → $80 gana 9, $110 gana 4.

---

## 2. Use-case fit — Peso 25%

Qué tan bien los specs matchean el use case.

- Si hubo preguntas en Paso 5: scoring contra las respuestas explícitas.
- Si no hubo preguntas: scoring contra el use case inferido del set (ej: cafeteras de 10-12 cups → use case "casa o oficina pequeña").

Guidance:
- **9-10:** Cubre el use case con margen, sin over-engineering ni features inútiles.
- **7-8:** Cubre el use case principal, alguna feature menor faltante.
- **5-6:** Cubre lo básico pero hay un trade-off relevante (ej: cumple pero requiere paso extra).
- **3-4:** Cumple parcial, faltan features importantes para el use case.
- **0-2:** Mismatch claro (ej: 4-cup coffee maker para familia de 6).

---

## 3. Trust + risk — Peso 15%

Confiabilidad del listing y del producto en sí.

Penaliza:
- Patrón de reviews concentrado en <30 días con lenguaje idéntico o muy genérico → -2 a -4.
- Vendedor 3rd party sin track record visible → -1 a -2.
- Marca creada hace <12 meses sin presencia histórica detectable → -1.
- Listing muy reciente sin track record → -1.
- Generic brand chino-genérica vs marca conocida → -1.

Premia:
- Warranty + servicio en US: +1.
- Q&A reales en cantidad: +1.
- Marca con historia de respaldo post-venta: +1.

Guidance:
- **9-10:** Marca establecida, sold by Amazon o por el brand directo, sin red flags.
- **7-8:** Marca decente, vendedor confiable.
- **5-6:** Neutral, sin señales fuertes en ningún sentido.
- **3-4:** Una red flag clara.
- **0-2:** Múltiples red flags o patrón claro de manipulación.

---

## 4. Quality signals — Peso 15%

Rating promedio × volumen de reviews × reconocimiento de marca.

**Nota importante:** El usuario muchas veces filtra a productos top-rated antes de mandarlos al skill. Esto significa que rating y volumen rara vez discriminan en el set — todos van a estar 4.4-4.7. Por eso este criterio pesa menos que value y fit. Cuando los productos sí difieren, las reglas duras abajo capturan los casos extremos.

Reglas duras (capean el score):
- Rating <3.8 con ≥200 reviews → cap en 4/10.
- Rating ≥4.5 con ≥1000 reviews → mínimo 8/10.
- <50 reviews → cap en 6/10 (señal débil por incertidumbre).

Bonus:
- "Amazon's Choice" o "Best Seller" en categoría legítima: +1.
- Marca conocida vs marca genérica: +1.

Guidance:
- **9-10:** ≥4.5 stars, ≥1000 reviews, marca conocida.
- **7-8:** ≥4.3 stars, ≥300 reviews, marca decente.
- **5-6:** 4.0-4.3 stars, volumen moderado.
- **3-4:** <4.0 stars o volumen muy bajo.
- **0-2:** <3.5 stars con volumen significativo (señal clara de mal producto).

---

## 5. Practicality — Peso 10%

Fricciones de uso real que no caen en las otras categorías.

Considerá:
- Warranty explícito (1+ año).
- Accesorios incluidos vs cobro extra.
- Ecosystem fit (USB-C, estándar abierto, repuestos universales).
- Tiempo de entrega a la casa del usuario, relativo al set.
- Garantía utilizable en Costa Rica (tienda local o marca con servicio en CR) vs garantía que exige reenviar a EE. UU.
- Disponibilidad de repuestos / variantes de talla / color.

El flete ya está sumado al costo en Value for money (ver `envio.md`). No restar otra vez por peso o volumen.

**Ajustes de entrega CR (parte de practicality):**
- Llega ≥2 semanas después que la opción más rápida del set: restar 1.
- Tienda local con envío a domicilio: sumar 1. Retiro en tienda obligatorio: sin ajuste.
- Batería de litio grande que obliga a marítimo: restar 1.
- Garantía solo en EE. UU. para un producto que suele fallar o necesitar servicio (electrodomésticos, electrónica cara): restar 1.
- Producto de una tienda local con garantía local (ver la sección Tiendas locales de los ajustes del usuario). Sumar 1 si el resto del set es importado con garantía solo en EE. UU. o sin garantía (reacondicionados con garantía para residentes de EE. UU.).

Guidance:
- **9-10:** Garantía usable en CR, accesorios incluidos, llega rápido o a domicilio.
- **7-8:** Lo standard, sin sorpresas negativas.
- **5-6:** Neutral.
- **3-4:** Algo se cobra aparte, o tarda mucho más que el resto.
- **0-2:** Múltiples fricciones (sin garantía, accesorios extra obligatorios, entrega lenta y sin garantía local).

---

## Cómputo del score final

```
score_final = round(sum(score_i × peso_i) × 10)
```

Pesos: 0.35 + 0.25 + 0.15 + 0.15 + 0.10 = 1.00.

Si todos los criterios = 10 → score 100. Si todos = 0 → score 0.

---

## Bandas (uso interno, no se imprimen al usuario)

- **85-100:** Clear top pick, comprar este.
- **70-84:** Good pick, recomendable.
- **55-69:** Acceptable, considerar trade-offs.
- **<55:** Skip o buscar alternativas.

En comparaciones lo que importa es el **ranking relativo dentro del set**, no la banda absoluta. Las bandas solo se usan para:
- Detectar set débil (todos <55 → sugerirle al usuario buscar competidores externos al set actual).
- Justificar si vale la pena comprar el top o seguir buscando.
