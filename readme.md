# Nexus 2025: Autonomous Growth Engine 🚀

**Project Goal:** To bridge the gap between 2025 tech breakthroughs and 2026 career strategy using a Multi-Agent AI System.

## 🌟 Overview

**Nexus 2025** is an Agentic AI system that automates the process of year-end technology reviews and future skill-mapping. Instead of manually browsing news, this system deploys a "Crew" of autonomous agents to research the most significant breakthroughs of 2025 and architect a specialized learning roadmap for Q1 2026.

### Why this:

* **Time Efficiency:** Reduces hours of manual research to 90 seconds of autonomous execution.
* **Precision:** Targets specific breakthroughs like **Agentic AI** and **Multimodal Reasoning** that are trending as of today.

---

## 🛠️ Technical Stack

* **Orchestration:** [CrewAI](https://crewai.com) (Multi-Agent Framework)
* **LLM Engine:** [Groq Cloud](https://groq.com) (Llama-3.3-70b-versatile)
* **Search Infrastructure:** DuckDuckGo Search API
* **Integration Layer:** [LiteLLM](https://github.com/BerriAI/litellm)
* **Language:** Python 3.11+

---

## 🤖 System Architecture & Logic

The system consists of two specialized agents collaborating in a sequential workflow:

1. **Tech Trends Analyst:** Scours the web for 2025's top 5 breakthroughs.
2. **Career Success Architect:** Converts raw research into a structured, week-by-week Q1 2026 roadmap.

### The Agentic Reasoning Loop (Terminal Logs)

```text
╭──────────────── Agent Started ────────────────╮
│ Agent: Tech trends analyst                     │
│ Task: Research 2025 tech trends in AI...       │
╰───────────────────────────────────────────────╯

Thought: To identify the 5 most significant tech breakthroughs of 2025, 
I need to research trends in AI and the software industry.

Using Tool: search
Action Input: {"query": "2025 AI and software industry trends"}

Observation: 
- Google released Gemini 3 and Gemma 3 (enhanced reasoning).
- Agentic AI emerged as the dominant trend for 2025.
- Anthropic announced Claude Opus 4.5.
- AI-driven scientific innovation accelerated in healthcare/robotics.

Final Answer: 
The top 5 breakthroughs are:
1. Gemini 3/Gemma 3 (Multimodality)
2. Agentic AI (Autonomous Decision Making)
3. Virtual Assistant Advancements
4. Claude Opus 4.5 (Self-aligned AI)
5. AI-driven Scientific Innovation

```

---

## 🗓️ Output: Q1 2026 Strategic Roadmap

### **Month 1: January 2026 - Foundations**

* **Focus:** Core AI/ML principles and Multimodal models.
* **Project:** Build an image classifier using TensorFlow/PyTorch.
* **Study:** Deep dive into Gemini 3 & Gemma 3 reasoning capabilities.

### **Month 2: February 2026 - Advanced Systems**

* **Focus:** Transformers and AI Alignment (Claude Opus 4.5 logic).
* **Project:** Prototype a virtual assistant integrated with IoT for home automation.

### **Month 3: March 2026 - Agentic Integration**

* **Focus:** Mastering **Agentic AI** principles.
* **Project:** Develop a prototype virtual assistant that uses autonomous decision-making for personalized recommendations.

---

## 🚀 Installation & Usage

1. **Clone the repository:**
```bash
git clone https://github.com/jayanth-yjr/NEXUS.git
cd NEXUS

```


2. **Install dependencies:**
```bash
pip install -r requirements.txt

```


3. **Set your API Key:**
write the api key in the .env file
```.env file
GROQ_API_KEY=your_key_here

```


4. **Run the engine:**
```bash
python nexus.py

```
