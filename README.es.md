# model-orchestration

> English: [README.md](README.md)

Plugin de Claude Code para **enrutar el trabajo al modelo correcto**: Opus decide, Sonnet implementa, Haiku explora. Incluye dos subagentes y un skill que comprueba, con tus propios transcripts, en qué modelo corrió realmente cada subagente.

Opus es el mejor modelo para lo difícil y la forma más rápida de gastar la ventana de 5 horas. La mayor parte de una sesión no es difícil: leer archivos, ubicar código, tipear un cambio ya decidido. Mandar eso a modelos más baratos mantiene la calidad de Opus donde importa y estira la ventana.

## El método

| Rol | Modelo | Qué hace |
|---|---|---|
| Sesión principal | Opus | Planifica, revisa el diff, decide |
| Subagente `implementer` | Sonnet | Ejecuta un cambio ya decidido |
| Subagente `Explore` | Haiku | Lee y ubica código, devuelve una conclusión |

Dos detalles hacen que funcione:

1. **Nombrar `Explore` al agente de Haiku.** El Explore de fábrica de Claude Code hereda el modelo de tu sesión, así que en Opus lee archivos con Opus. Un archivo de agente llamado `Explore` con `model: haiku` ocupa su lugar.
2. **No pasar `model:` al despacharlo.** Un `model` explícito en la llamada a `Agent` pisa el del archivo. Si un despachador o un skill lo pasa, el Haiku del archivo nunca se usa.

## Instalación

```
/plugin marketplace add PapiScholz/claude-model-orchestration
/plugin install model-orchestration@claude-model-orchestration
```

**Paso obligatorio para Explore.** El plugin solo **no** reemplaza al Explore de fábrica. Probado en un contenedor limpio (Claude Code 2.1.337, sesión en Sonnet, `Explore` despachado sin `model`): con solo el plugin instalado el Explore corrió en Sonnet, el modelo de la sesión; tras copiar `explore.md` a nivel usuario corrió en Haiku. Por eso hay que copiar el archivo a nivel usuario:

```
cp agents/explore.md ~/.claude/agents/explore.md      # macOS / Linux
Copy-Item agents\explore.md $HOME\.claude\agents\     # PowerShell
```

## Que Opus delegue

Los agentes solo ayudan si la sesión principal los usa. Agrega esto a tu `CLAUDE.md` (de usuario o de proyecto). El mismo texto está en [`CLAUDE-snippet.md`](CLAUDE-snippet.md):

```markdown
## Delegation
- Implementing an approved plan or a task already decided: dispatch the `implementer` subagent (Sonnet), one dispatch per task. Do not use a general-purpose agent on the session model for it.
- Searching or reading many files to locate something: dispatch `Explore` (Haiku). Do not set `model` on that call.
- Opus plans, reviews the diff and decides. Design and correctness reviews are the legitimate use of Opus in a subagent.
```

## Verificar que funciona: el skill `audit-models`

La configuración no es evidencia: una línea `model: haiku` dice lo que pediste, el transcript dice lo que corrió. El skill cuenta las corridas de subagentes por tipo y modelo desde `~/.claude/projects/**/subagents/`, en local y solo lectura.

```
python skills/audit-models/scripts/audit_models.py --days 14
python skills/audit-models/scripts/audit_models.py --type Explore --days 30
python skills/audit-models/scripts/audit_models.py --model opus --show-prompts
```

O pídele a Claude: "audita en qué modelo corrieron mis subagentes". Solo biblioteca estándar, Python 3.9+.

Cuando una fila se desvía hay dos causas con arreglos distintos: el archivo del agente no se está usando, o el despachador pasó un `model` explícito. El skill explica cómo distinguirlas.

## Un ejemplo medido

Una comparación interna sobre la misma tarea con tests ocultos (14/14 en las tres), costo en unidades arbitrarias:

| Configuración | Costo |
|---|---|
| Opus solo | 1,62 |
| Opus planifica, `implementer` (Sonnet) escribe | 1,07 |
| Sonnet solo | 0,77 |

Es una sola tarea de un solo proyecto: tómalo como ilustración de la dirección, no como benchmark. Mide con tu propio trabajo usando el skill de auditoría.

## Estructura

```
.claude-plugin/plugin.json
agents/explore.md            Haiku, búsqueda de solo lectura
agents/implementer.md        Sonnet, ejecuta un cambio ya decidido
skills/audit-models/         verifica el enrutamiento desde los transcripts locales
CLAUDE-snippet.md            reglas de delegación para pegar en tu CLAUDE.md
```

## Licencia

MIT
