# Daily automática

Guía de configuración y resolución de problemas del workflow
[`.github/workflows/daily.yml`](../.github/workflows/daily.yml).

## 1. Qué hace

Cada día laborable a las 9:00 (Europe/Madrid) el workflow:

1. Crea un issue con la plantilla de daily (`Daily — dd/mm/yyyy`).
2. Le pone la etiqueta `daily`.
3. Lo añade al tablero **Olist Data Automation** con `Estado daily = Nueva`.

El issue es común para todo el equipo: cada uno escribe su parte. La tarjeta se mueve a
`Completadas` a mano, que hace de historial.

## 2. Requisitos

| Elemento | Dónde | Para qué |
| :--- | :--- | :--- |
| `daily.yml` en la rama **por defecto** (`main`) | `.github/workflows/daily.yml` | Los `schedule` solo se ejecutan desde la rama por defecto. |
| Secreto **`DAILY_TOKEN`** | Settings → Secrets and variables → Actions | Es el `GH_TOKEN` con el que `gh` crea el issue y lo añade al tablero. |
| Token con scopes **`repo`** y **`project`** | Cuenta de GitHub | `repo` para crear el issue; `project` para el tablero. |

> Sin `DAILY_TOKEN` el workflow arranca y falla con `GH_TOKEN` vacío y `exit code 4`.
> Sin el scope `project` el issue se crea, pero **no aparece en el Kanban** y el run acaba en rojo.

## 3. Configuración paso a paso

### 3.1 Crear el token

1. Ir a <https://github.com/settings/tokens> → *Generate new token (classic)*.
2. Nombre: `daily-olist`.
3. Caducidad: **14 días** (el proyecto dura una semana, máximo dos).
4. Marcar **`repo`** y **`project`**.
5. Copiar el token (`ghp_...`): no se vuelve a mostrar.

### 3.2 Guardarlo como secreto

1. Repositorio → **Settings → Secrets and variables → Actions**.
2. **New repository secret**.
3. Nombre: **`DAILY_TOKEN`** (exacto, en mayúsculas).
4. Valor: el token.
5. *Add secret*.

### 3.3 Probarlo sin esperar al día siguiente

1. Repositorio → **Actions → Daily → Run workflow**.
2. Rama: `main` → *Run workflow*.
3. En unos 30 segundos debe aparecer el issue `Daily — dd/mm/yyyy`.

### 3.4 Verificar

- El issue existe y lleva la etiqueta `daily`.
- Aparece en la vista **Dailies** del tablero, columna **Nueva**.
- El run está en verde.

## 4. Diagnóstico rápido

| Síntoma | Causa | Solución |
| :--- | :--- | :--- |
| **0 ejecuciones** del workflow | El `schedule` no se ha registrado o GitHub lo ha retrasado | Lanzarlo a mano (*Run workflow*) y revisar al día siguiente |
| Run en rojo, log con `GH_TOKEN:` vacío | Falta el secreto `DAILY_TOKEN` | Crearlo (§3.2) |
| Run en rojo con `403` o `Resource not accessible` | Token sin scopes | Regenerarlo con `repo` y `project` |
| Issue creado pero **no está en el Kanban** | Falta el scope `project`, o los IDs del tablero han cambiado | Añadir el scope; revisar `PROJECT_ID`, `DAILY_FIELD_ID` y `NUEVA_OPTION_ID` en el workflow |
| Run en rojo con `401` | El token ha caducado | Regenerarlo y actualizar el secreto |
| Se crea la daily dos veces | No debería ocurrir: el workflow comprueba el título antes de crear | Si pasa, revisar la comprobación de duplicados |

## 5. Programación y su punto débil

```yaml
on:
  schedule:
    - cron: "0 7,8 * * 1-5"
```

Hay dos horas en UTC porque Madrid cambia de horario: a las **07:00 UTC** son las 09:00 en
verano y a las **08:00 UTC** son las 09:00 en invierno. Después, el workflow comprueba la hora de
Madrid y solo actúa si es exactamente `09`.

**Punto débil:** si GitHub retrasa la ejecución más de 59 minutos, la hora ya no es `09` y ese día
no se crea la daily. GitHub no garantiza puntualidad en los `schedule`.

**Mejora opcional:** quitar la comprobación de hora y confiar solo en el anti-duplicados por
título. Así, aunque el run llegue tarde, la daily se crea igual:

```yaml
      - name: Create daily issue
        env:
          GH_TOKEN: ${{ secrets.DAILY_TOKEN }}
          GH_REPO: ${{ github.repository }}
        run: |
          set -euo pipefail
          DATE_DISPLAY=$(TZ=Europe/Madrid date +%d/%m/%Y)
          TITLE="Daily — $DATE_DISPLAY"
          if gh issue list --repo "$GH_REPO" --state all --search "$TITLE in:title" --limit 10 --json title --jq '.[].title' | grep -Fxq "$TITLE"; then
            echo "Ya existe: $TITLE"
            exit 0
          fi
          # ...resto del paso sin cambios
```

## 6. Mantenimiento

- **Caducidad del token:** 14 días. Al expirar, el workflow falla con `401`; se regenera y se
  actualiza el secreto.
- **Autor de los issues:** los crea el dueño del token. Si debe constar como del equipo, usar una
  cuenta de servicio.
- **IDs del tablero:** `PROJECT_ID`, `DAILY_FIELD_ID` y `NUEVA_OPTION_ID` están escritos a mano.
  Si se recrea el proyecto o se renombra el campo `Estado daily`, hay que actualizarlos.
- **Al cerrar el proyecto:** desactivar el workflow (*Actions → Daily → Disable workflow*) para que
  deje de crear dailies.
