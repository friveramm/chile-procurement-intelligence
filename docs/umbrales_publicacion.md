# Umbrales de publicación por clase · evidencia y propuesta

[Propuesta de arquitectura](arquitectura_analitica.md) · [Capa analítica](capa_analitica.md) · [Método de segmentación](metodo_segmentacion_2025.md)

**Estado.** El 13-12-2026 se aprobaron de forma provisional los tres criterios siguientes, que se implementan como variables configurables de [dbt_project.yml](../dbt/dbt_project.yml):
- Mediana y RIC desde 50 OC monetarias válidas dentro del corte (`umbral_mediana_n`).
- Tolerancia de 20 % para la sensibilidad del HHI (`tolerancia_sensibilidad_hhi`).
- Cobertura como advertencia visible y no como filtro (`umbral_cobertura_advertencia`).

Siguen pendientes los percentiles de cola (`min_obs_cola`, ya calculado como bandera) y la marca «pocas observaciones», que no está implementada. Población analizada: 1.981 clases con OC de actividad en 2025, excluido `SIN_CLASIFICAR`. Su neto monetario suma 13.845,06 mil millones de CLP, que cuadra con el neto conciliado nacional (14.404,70) menos el Convenio Marco sin clasificar (559,63).

```bash
.venv-dbt/bin/python -m chile_procurement.warehouse.umbrales
```

## 1. Fundamento: censo, no muestra

Las OC publicadas son el registro completo del período bajo los filtros acordados, no una muestra aleatoria. Un intervalo de confianza muestral respondería otra pregunta, cuánto variaría el indicador con otra muestra, y aquí no hay muestreo. Lo que sí importa para publicar es:

1. **Estabilidad.** ¿Cambia mucho la cifra si se retira una sola orden? Se usa la misma lógica que el rango de influencia del HHI del piloto. Para la mediana, retirar una observación solo mueve el valor entre los datos centrales:

   - Con n impar (n = 2m + 1), la mediana posible va de (v₍ₘ₎ + v₍ₘ₊₁₎)/2 a (v₍ₘ₊₁₎ + v₍ₘ₊₂₎)/2.
   - Con n par (n = 2m), va de v₍ₘ₎ a v₍ₘ₊₁₎.

   La sensibilidad relativa es el ancho de ese rango dividido por la mediana. La fórmula SQL se contrastó con un recálculo por fuerza bruta en 40 clases elegidas al azar, sin diferencias.
2. **Cotas aritméticas.** Con k actores, el HHI no puede ser menor que 10.000 / k. CRk no existe con menos de k actores. Un percentil de cola necesita observaciones más allá de su posición.
3. **Cobertura.** Si una fracción u del valor real no se observa, el HHI real puede ser apenas (1 − u)² veces el observado. Ocurre cuando el valor faltante está muy repartido.

## 2. Resultados

### Estabilidad según el número de OC monetarias

Cada fila resume las clases del tramo. P50 es la clase típica y P90 una clase desfavorable dentro del tramo.

| OC monetarias | Clases | Mediana: P50 | Mediana: P90 | HHI: P50 | HHI: P90 |
|---|---:|---:|---:|---:|---:|
| 1–11 | 264 | 52,5 % | 209,1 % | 43,5 % | 72,4 % |
| 12–29 | 193 | 19,4 % | 55,1 % | 40,0 % | 78,7 % |
| 30–49 | 122 | 8,2 % | 23,1 % | 32,7 % | 76,1 % |
| 50–99 | 152 | 4,2 % | 11,6 % | 35,9 % | 77,2 % |
| 100–199 | 204 | 2,1 % | 6,9 % | 29,8 % | 71,5 % |
| 200–499 | 296 | 1,0 % | 3,0 % | 22,3 % | 67,0 % |
| 500–999 | 242 | 0,4 % | 1,4 % | 21,6 % | 72,6 % |
| 1000+ | 507 | 0,1 % | 0,6 % | 14,8 % | 55,5 % |

**Lectura.**

- **La mediana se estabiliza con el tamaño.** Desde unas 50 OC, retirar una orden la mueve menos de un 12 % incluso en las clases desfavorables.
- **El HHI no se estabiliza con el tamaño.** Con más de 1.000 OC, la clase típica todavía varía un 15 % al retirar una sola orden. Las órdenes muy grandes pesan tanto en la suma de cuadrados que ningún umbral de n garantiza estabilidad. Ejemplo del piloto: suministros de impresión (17.763 OC) varía 4,4 %, mientras que comedor y banquetes (29.452 OC) varía 11,9 %.

### Cobertura de clases y neto según n y actores

Las filas exigen n OC monetarias y las columnas al menos k proveedores y k compradores con peso positivo. Cada celda muestra las clases que cumplen y su porcentaje del neto clasificado.

| n \ k | 1 | 3 | 5 | 10 |
|---|---|---|---|---|
| ≥ 1 | 1.979 · 100,00 % | 1.879 · 99,98 % | 1.806 · 99,93 % | 1.671 · 99,41 % |
| ≥ 12 | 1.716 · 99,92 % | 1.712 · 99,92 % | 1.702 · 99,90 % | 1.664 · 99,41 % |
| ≥ 30 | 1.523 · 99,38 % | 1.522 · 99,37 % | 1.518 · 99,36 % | 1.509 · 99,29 % |
| ≥ 50 | 1.401 · 99,11 % | 1.401 · 99,11 % | 1.398 · 99,09 % | 1.393 · 99,04 % |
| ≥ 100 | 1.249 · 98,27 % | 1.249 · 98,27 % | 1.247 · 98,26 % | 1.246 · 98,24 % |
| ≥ 200 | 1.045 · 94,99 % | 1.045 · 94,99 % | 1.044 · 94,99 % | 1.044 · 94,99 % |
| ≥ 500 | 749 · 91,25 % | 749 · 91,25 % | 749 · 91,25 % | 749 · 91,25 % |
| ≥ 1000 | 507 · 83,99 % | 507 · 83,99 % | 507 · 83,99 % | 507 · 83,99 % |

**Lectura.** El valor se concentra en pocas clases grandes. Exigir 100 OC deja fuera 732 clases, pero solo el 1,73 % del neto. Exigir actores apenas cambia el resultado desde n ≥ 12. Hay 1.981 clases en total: una no tiene OC monetarias y en otra todos los netos son cero.

### HHI estable según la tolerancia

Clases con n ≥ 30 y al menos 3 actores por lado, cuyo rango de influencia, (máximo − mínimo) / HHI, no supera la tolerancia s.

| s | Clases | Neto clasificado |
|---|---:|---:|
| 10 % | 245 | 27,31 % |
| 20 % | 681 | 42,09 % |
| 30 % | 946 | 63,88 % |
| 50 % | 1.226 | 77,82 % |

### Cobertura neta

La mediana de la cobertura neta por clase es 100 % y el percentil 5 es 99,77 %. Solo 5 clases quedan bajo 90 %. Otras 7 tienen cobertura **no evaluable**: la regla del piloto deja el indicador vacío cuando hay algún neto observable negativo. Entre ellas están clases grandes, como servicios de personal temporal (156 mil millones de CLP, con 1 orden negativa entre 19.101) y kits de ensayo (65 mil millones). Si la cobertura se usara como filtro, esas clases se excluirían por un artefacto y no por baja cobertura. Además, esta cobertura mide la retención dentro de lo observable en CLP y no incluye el Convenio Marco sin clasificar.

## 3. Propuesta revisada

| Nivel | Métricas | Requisito | Fundamento | Cobertura |
|---|---|---|---|---|
| Totales | Neto, OC, actores, evolución mensual y canales | ≥ 1 OC. Propuesta pendiente: marca «pocas observaciones» con menos de 12 OC | Son sumas y recuentos del registro, no estimaciones | 1.979 clases · 100 % |
| Centro de la distribución | Mediana y RIC | n ≥ **50** | La mediana se mueve menos de 12 % al retirar una OC en el P90 de las clases (23 % con 30, 7 % con 100) | 1.401 · 99,11 % |
| Colas | P90, P95 y P99 | n ≥ 50, 100 y 500, respectivamente | Al menos 5 OC más allá del percentil: n × (1 − p) ≥ 5 | 1.401, 1.249 y 749 clases |
| Concentración | HHI, CR1, CR5 y CR10 | ≥ 2 actores con peso positivo, sin peso sin identificar y ≥ k actores para CRk. **Siempre se muestra junto al rango de influencia** | Cotas aritméticas. n no basta para la estabilidad | 1.922 clases (k = 2) |
| «Baja sensibilidad a la exclusión de una orden» | Etiqueta y comparaciones entre clases | Amplitud relativa ≤ **20 %** del HHI. Para comparar dos clases, sus rangos no deben solaparse (regla del piloto) | Medición directa de la sensibilidad de cada clase | 681 · 42,09 % |
| Cobertura | Advertencia, no filtro | Marca «cobertura baja» bajo 90 % y «no evaluable» si está vacía | Evita excluir clases grandes por una sola orden negativa | 5 y 7 clases marcadas |

Los mismos requisitos se aplican **dentro de cada corte**. Una clase puede tener mediana anual y no tenerla en un mes o una región concretos.

**Fórmula.** Amplitud relativa = (máxᵢ H₋ᵢ − mínᵢ H₋ᵢ) / H, donde H₋ᵢ = 10.000 × (S − 2aᵢxᵢ + xᵢ²) / (T − xᵢ)² es el HHI al retirar la OC i. La etiqueta no demuestra estabilidad temporal ni representatividad estadística, solo que ninguna OC individual cambia mucho el índice.

**Por qué 20 % y no otro valor.** Es un criterio de comunicación, no un resultado estadístico. Con 20 %, una clase con HHI 1.000 se mueve como máximo entre unos 900 y 1.100 al retirar una orden, lo que permite describirla sin que una sola compra cambie la conclusión. Con 30 % se gana un 22 % del neto, pero se aceptan variaciones de ±150 puntos. Con 10 %, solo el 27 % del neto tendría la etiqueta. En todos los casos el HHI y su rango siguen visibles. La etiqueta solo decide cómo se presenta la lectura.

## 4. Estado de las decisiones

| Decisión | Estado |
|---|---|
| Mediana y RIC desde 50 OC monetarias en el corte | Aprobada provisionalmente e implementada (`mediana_publicable`) |
| Tolerancia de 20 % para la sensibilidad del HHI | Aprobada provisionalmente e implementada (`*_clp_hhi_sensibilidad`) |
| HHI de alta sensibilidad | Se publica con su rango y con la etiqueta «Alta sensibilidad a la exclusión de una orden» |
| Cobertura como advertencia | Aprobada provisionalmente e implementada (`advertencia_cobertura`) |
| Percentiles de cola (n × (1 − p) ≥ 5) | Pendiente. Se calcula como bandera (`p90_publicable` y siguientes) |
| Marca «pocas observaciones» | Pendiente, no implementada |
