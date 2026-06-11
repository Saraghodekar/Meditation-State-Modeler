# Meditation-State-Modeler
NLP tool that scores post-meditation free-writes on cognitive metrics
# Meditation State Modeler 

I grew up in a Hindu-Buddhist household where meditation wasn't just a wellness trend, but a way of life. Morning prayers, breathing exercises, sitting in stillness before the chaos of the day. It was normal. In my youth, I often took these practices for granted, but after reading about the observable impact it can have on your brain, I decided to revisit it. 

In college, I started studying neuroscience and data science, and I wondered what is actually happening in the brain during meditation?  How does sitting quietly change the way you think, feel, and process the world?

This project is my attempt to connect those two worlds.

---

## What it does

After a meditation session, you do a short free-write — stream of consciousness, no structure needed. The app analyzes your text using the Anthropic API and scores your cognitive state across four neuroscience-backed metrics:

| Metric | What it measures |
|---|---|
| **DMN Suppression** | How much your brain has quieted self-referential, mind-wandering thought |
| **Attentional Stability** | Whether your attention feels sustained and coherent vs. scattered |
| **Interoceptive Awareness** | How grounded you are in your body — breath, sensation, physical presence |
| **Equanimity** | Emotional tone without reactivity — feelings noticed, not amplified |

Each metric maps to real neurological research. DMN suppression connects to Judson Brewer's work on the medial prefrontal cortex. Interoceptive awareness maps to insula activation studied by Farb et al. 

Over time, your sessions accumulate in a local database and the app shows you trend charts. You start to see patterns: which metrics improve, which days feel different, how your practice is actually changing.

---

## Stack

- **Python** + **FastAPI** — backend API
- **Anthropic API** (Claude) — linguistic analysis and scoring
- **SQLite** — local session storage
- **Chart.js** — trend visualization
- **Vanilla HTML/CSS** — frontend

---

## Running it locally

**1. Clone the repo**
```bash
git clone https://github.com/Saraghodekar/Meditation-State-Modeler.git
cd Meditation-State-Modeler
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Add your Anthropic API key**

Create a `.env` file in the project root:
```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

**4. Run**
```bash
python main.py
```

Open `http://127.0.0.1:8000` in your browser.

---

## Why language?

The interesting bet this project makes is that your *words* after a session are a proxy for your *brain state* during it. This is based on the language patterns associated with DMN activity, attentional states, and emotional regulation that are well-documented. Instead of using EEGs, or other tools that aren't accessible on a day-to-day basis, you just have to use your words. 

It's not perfect. it was a tool for reflection, built at the intersection of a practice I grew up with and a field I'm learning to work in.

---

## References

- Brewer et al. (2011). Meditation experience is associated with differences in default mode network activity. *PNAS.*
- Lutz et al. (2008). Attention regulation and monitoring in meditation. *Trends in Cognitive Sciences.*
- Farb et al. (2007). Attending to the present: mindfulness meditation reveals distinct neural modes of self-reference. *Social Cognitive and Affective Neuroscience.*
- Desbordes et al. (2012). Effects of mindful-attention and compassion meditation training on amygdala response. *Frontiers in Human Neuroscience.*

---

*Built by Sara Ghodekar — data science + behavioral neuroscience @ Northeastern University*
