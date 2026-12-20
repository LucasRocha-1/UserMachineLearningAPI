# UserMachineLearningAPI

Biblioteca genérica de **aprendizado / modelagem do usuário**, extraída e abstrata do sistema de reação do jogador do mod XenoDirector.

Captura sinais de reação a eventos, mantém histórico *bounded* (não cresce sem limite), calcula scores contínuos e classifica um **estilo de usuário**. Pronta para evoluir de regras simples para modelos de ML (sklearn, etc.).

## O que este projeto NÃO é
- Não depende de RimWorld nem de nenhum jogo.
- Não observa a UI sozinho: o **host** envia amostras (`ReactionSample`) ou sinais brutos.

## Conceitos

| Conceito | Papel |
|----------|--------|
| `ReactionSample` | Uma observação pós-evento (métricas genéricas) |
| `UserStyle` | Estilo discreto: balanced, aggressive, cautious, story_driven, comfort_seeker, exploiter |
| `UserReactionProfile` | Scores 0..1 + estilo + histórico FIFO limitado |
| `SignalMapper` | Converte sinais do seu domínio → `ReactionSample` |
| `UserObserver` | Fachada para registrar reações e consultar perfil |
| `ProfileStore` | Serialização JSON (salvar/carregar entre sessões) |

### Scores (0..1)
- **aggression** — reage de forma ofensiva / busca risco
- **caution** — evita perdas, reage a danos
- **story_seeking** — engaja com cadeias narrativas / quests
- **exploitation** — “quebra” ou min-max eventos

## Instalação

```bash
cd UserMachineLearningAPI
pip install -e .
# opcional ML:
pip install -e ".[ml]"
```

## Uso mínimo

```python
from user_ml import UserObserver, ReactionSample, UserStyle

obs = UserObserver(max_samples=128)

obs.record(ReactionSample(
    event_id="raid_small",
    reward_delta=120.0,      # ganho/perda de recurso
    loss_count=0,            # perdas unitárias (mortes, falhas…)
    mood_delta=5.0,          # sentimento / satisfação
    was_story_chain=False,
    was_exploited=False,
))

obs.record(ReactionSample(
    event_id="quest_hard",
    reward_delta=-50,
    loss_count=2,
    mood_delta=-20,
    was_story_chain=True,
    was_exploited=False,
))

profile = obs.profile
print(profile.style, profile.aggression, profile.caution)
print(profile.to_dict())
```

## Integração com GenericStorytellerAPI

```python
from generic_storyteller import EventContext
from user_ml import UserObserver

obs = UserObserver()
# ... após cada evento, obs.record(...)
ctx = EventContext(user_profile=obs.profile, tension=0.4)
# passar ctx ao StorytellerOrchestrator.propose(ctx)
```

Os micro-cérebros do storyteller já fazem *duck-typing* do `style` do perfil.

## Evolução para ML real

O classificador padrão é baseado em limiares (como no mod original).  
Com extras `[ml]` você pode treinar um classificador sklearn sobre o histórico exportado e plugar via `profile.set_classifier(fn)`.

## Estrutura

```
src/user_ml/
  __init__.py
  models.py
  profile.py
  observer.py
  store.py
examples/
  basic_demo.py
tests/
  test_profile.py
```
