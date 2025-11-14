# Research Agent 

I built an autonomous AI agent that can research topics and write reports. Pretty cool to watch it work!

## What Does It Do?

You ask it a question, and it:
- Figures out what to search for
- Does multiple searches to gather info
- Puts everything together
- Creates a nice markdown report

It's like having a research assistant that works on autopilot.

## Getting Started

You'll need Python 3.8+ and an OpenAI API key.

### Setup Steps

**1. Set up your environment**
```bash
cd research-agent
python3 -m venv venv
source venv/bin/activate  # Mac/Linux
# or venv\Scripts\activate for Windows
```

**2. Install what you need**
```bash
pip install -r requirements.txt
```

**3. Add your OpenAI key**

Create a file called `.env` and put your API key in it:
```
OPENAI_API_KEY=sk-your-key-here
```

Get a key at https://platform.openai.com/api-keys

**4. Run it!**
```bash
python main.py "What are AI agents?"
```

## Example Run

Here's what it looks like in action:
```bash
python main.py "What are the benefits of AI in healthcare?"
```

The agent will:
- Think about what information it needs
- Search a couple times to gather details
- Create a comprehensive report with sections and bullet points
- Save it as a markdown file

Takes about 10-20 seconds depending on the question.

## What's Inside
```
research-agent/
├── agent.py          # The brain - makes decisions
├── tools.py          # The hands - does the work
├── main.py           # Entry point
├── config.py         # Settings
└── .env              # Your API key (don't commit this!)
```

## How It Actually Works

I implemented something called the "ReAct pattern" - Reasoning + Acting:

1. **Think** - "What do I need to know?"
2. **Act** - Search for that info
3. **Observe** - Look at what came back
4. **Repeat** - Keep going until done

The agent makes its own decisions about what to search for and when it has enough information to write the report. I don't tell it what to do - it figures it out.

## Cool Features

- Makes its own decisions (autonomous)
- Shows you what it's thinking (transparent)
- Won't run forever (has safety limits)
- Handles errors gracefully
- Creates professional-looking reports

## Settings

In `config.py` you can change:
```python
MODEL = "gpt-4o-mini"      # Which AI model (this one is cheap!)
MAX_ITERATIONS = 10        # Max loops before it stops
```

I'm using `gpt-4o-mini` because it's fast and costs almost nothing. Each run is less than a penny.

## Questions I've Tested

These all worked well:
```bash
python main.py "What is machine learning?"
python main.py "How do neural networks work?"
python main.py "Compare different types of AI agents"
python main.py "What are the challenges of deploying AI?"
```

## What I Learned Building This

This project taught me:
- How autonomous AI agents actually work
- The ReAct pattern (used in real production systems)
- OpenAI's function calling API
- How to make AI systems safe and controllable
- The difference between "smart" decision-making and tool execution

As someone working in tech leadership, I wanted hands-on experience with AI agents to really understand how they work under the hood.

## Current Status

**Working:**
- ✓ Agent makes autonomous decisions
- ✓ Uses multiple tools
- ✓ Creates markdown reports  
- ✓ Shows its reasoning process
- ✓ Has safety limits

**Todo (Maybe Week 2):**
- Real web search (right now it's using mock results to test the flow)
- Pull content from actual websites
- Track how much each run costs
- Add better error handling
- Write some tests

## Tech Stack

- OpenAI GPT-4o-mini (the brain)
- Python (the code)
- Just a few libraries (python-dotenv, requests, beautifulsoup4)

Simple stack, but it works!

## Cost

Super cheap with gpt-4o-mini:
- Each run: less than a penny
- Did 50+ test runs: cost like 25 cents
- You can test all day for under a dollar

## Common Issues I Hit

**"Module not found"**
- Make sure you activated the virtual environment
- Run `pip install -r requirements.txt` again

**"API key not found"**  
- Check your `.env` file exists
- Make sure it says `OPENAI_API_KEY=sk-...` with no spaces

**"Quota exceeded"**
- You need to add a payment method to your OpenAI account
- Don't worry, set a $5 or $10 limit and you're safe

**Agent keeps searching forever**
- Try a more specific question
- It has a 10-iteration limit built in as a safety net

## Why I Built This

I'm a tech professional and I wanted to:
- Actually build something, not just read about it
- Understand how autonomous agents work at a code level
- Have a portfolio piece that shows real engineering
- Learn patterns used in production AI systems

This was my weekend project to dive deep into AI agents. Way more fun than just taking a course!



