# Definición del churn mensual

## Problemas encontrados en los datos

| Problema | Qué he hecho |
|---|---|
| 30 cuentas de prueba (email `@reservia.test`) | Excluidas: no son clientes reales |
| Eventos duplicados (mismo `event_id` dentro del `payload`) | Me quedo con la primera aparición de cada `event_id` |
| `booking_cancelled` contiene «cancel», pero es cancelar una reserva, no la suscripción | No cuenta como baja; solo cuenta `subscription_cancelled` |
| La app 4.0 (diciembre) renombró la baja a `subscription_canceled` (una L). Sin arreglo, diciembre salía con churn 0 % | En `clean()` traduzco `subscription_canceled` → `subscription_cancelled`. El guardián (`check`) para el pipeline si aparece cualquier otro tipo de evento desconocido |

Sin limpiar hay 512 eventos `subscription_cancelled`; tras limpiar quedan 216.
Sin esta limpieza el churn saldría más del doble de alto.

## Definición

- **Baja**: evento `subscription_cancelled` de un cliente real.
- **Base** del mes: clientes reales con `signup_date` anterior al día 1 del mes y sin baja antes de ese día.
- **Churn** del mes = bajas del mes / base del mes.

Todas las fechas se tratan en UTC.

## Resultado

| Mes | Base | Bajas | Churn |
|---|---|---|---|
| 2026-09 | 1749 | 65 | 3,7 % |
| 2026-10 | 1762 | 71 | 4,0 % |
| 2026-11 | 1762 | 80 | 4,5 % |
| 2026-12 | 1754 | 61 | 3,5 % |

## Limitaciones

- Solo se mide a quien cancela. Un cliente que deja de usar la app sin cancelar no aparece como baja.
