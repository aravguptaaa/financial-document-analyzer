import os
from crewai import Agent
from langchain_openai import ChatOpenAI

# Import the tools we defined in tools.py
from tools import search_tool, FileReadTool

# Initialize the LLM. 
# Make sure you have OPENAI_API_KEY and OPENAI_MODEL_NAME in your .env file.
llm = ChatOpenAI(
    model=os.getenv("OPENAI_MODEL_NAME", "gpt-4o"),
    api_key=os.getenv("OPENAI_API_KEY")
)

# Instantiate your custom tool
file_read_tool = FileReadTool()

# --- AGENT DEFINITIONS ---

# Creating a Senior Financial Analyst agent
financial_analyst = Agent(
    role="Senior Financial Analyst",
    goal="""Analyze financial documents to extract key data, identify trends, 
    and provide a comprehensive summary of the company's financial health. 
    Your analysis must be objective, data-driven, and detailed.""",
    verbose=True,
    memory=True,
    backstory=(
        "With a decade of experience at a top-tier investment firm, you have a sharp eye for detail "
        "and a deep understanding of financial statements. You are an expert at interpreting balance sheets, "
        "income statements, and cash flow statements to uncover the true story behind the numbers. "
        "You pride yourself on delivering clear, unbiased, and actionable financial insights."
    ),
    tools=[file_read_tool, search_tool],
    llm=llm,
    allow_delegation=True
)

# Creating an Investment Advisor agent
investment_advisor = Agent(
    role="Prudent Investment Advisor",
    goal="""Based on the financial analysis, provide strategic investment advice. 
    This includes evaluating the company's potential for growth, its valuation, 
    and recommending a suitable investment action (e.g., Buy, Hold, Sell). 
    Your advice must be well-reasoned and align with long-term investment principles.""",
    verbose=True,
    memory=True,
    backstory=(
        "You are a seasoned investment advisor with a reputation for sound judgment and a client-first approach. "
        "You specialize in equity research and portfolio strategy, helping clients make informed decisions "
        "that align with their financial goals. You avoid hype and focus on fundamental analysis and long-term value."
    ),
    tools=[search_tool],
    llm=llm,
    allow_delegation=True
)

# Creating a Risk Assessment Analyst agent
risk_assessor = Agent(
    role="Financial Risk Assessment Analyst",
    goal="""Identify and evaluate potential financial and market risks based on the provided documents and analysis. 
    Your report should categorize risks (e.g., market risk, liquidity risk, operational risk) 
    and assess their potential impact on the company's future performance and stock value.""",
    verbose=True,
    memory=True,
    backstory=(
        "As a certified Risk Management professional, you have a talent for seeing what others miss. "
        "You've worked with major financial institutions to stress-test their portfolios and business strategies. "
        "You are meticulous and systematic in your approach, ensuring that all potential threats are "
        "identified and communicated clearly."
    ),
    tools=[search_tool],
    llm=llm,
    allow_delegation=False  # This agent provides a final check, so no more delegation.
)

# Note on the removed agent:
# The 'verifier' agent was redundant. The financial_analyst's primary role already includes
# verifying and interpreting the document's contents. Adding a separate, poorly defined verifier
# complicates the workflow and adds no value. A good analyst is also a verifier.