from openai import OpenAI
import json
from typing import List, Dict, Optional
import config
from tools import web_search, create_report

class ResearchAgent:
    """
    An autonomous research agent that uses GPT-4 with function calling
    to conduct multi-step research and generate reports.
    
    Architecture: ReAct Pattern (Reasoning + Acting)
    - Agent reasons about what to do next
    - Agent acts by calling tools
    - Agent observes results and repeats
    """
    
    def __init__(self):
        """Initialize the agent with OpenAI client and tool definitions"""
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.conversation_history = []
        self.tools = self._define_tools()
        self.iteration_count = 0
        
    def _define_tools(self) -> List[Dict]:
        """
        Define the tools available to the agent.
        These follow OpenAI's function calling format.
        
        Each tool definition tells GPT-4:
        - What the tool does (description)
        - What parameters it needs
        - When to use it
        """
        return [
            {
                "type": "function",
                "function": {
                    "name": "web_search",
                    "description": "Search the web for information on any topic. Returns relevant articles and snippets. Use this when you need factual information to answer the research question.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The search query. Be specific and use keywords. Example: 'machine learning applications 2024'"
                            }
                        },
                        "required": ["query"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "create_report",
                    "description": "Create and save a final markdown report with research findings. Use this when you have gathered enough information and are ready to compile your findings. This should be your LAST action.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "content": {
                                "type": "string",
                                "description": "The complete markdown-formatted report with sections, headers, and findings. Include an executive summary, main findings, and conclusion."
                            }
                        },
                        "required": ["content"]
                    }
                }
            }
        ]
    
    def run(self, research_question: str) -> str:
        """
        Main agent execution loop using the ReAct pattern.
        
        The agent will:
        1. REASON: Think about what information is needed
        2. ACT: Use tools to gather information
        3. OBSERVE: Analyze the results
        4. REPEAT: Until the task is complete
        
        Args:
            research_question: The question to research
            
        Returns:
            Final result (usually the report filename)
        """
        
        # System prompt defines the agent's behavior and personality
        system_prompt = """You are an intelligent research assistant agent. Your goal is to:

1. Understand the research question thoroughly
2. Break it down into searchable components  
3. Search for relevant information using the web_search tool (use it 2-3 times for comprehensive research)
4. Analyze and synthesize the information you find
5. Create a comprehensive markdown report using the create_report tool

IMPORTANT INSTRUCTIONS:
- Think step-by-step and explain your reasoning before each action
- Use web_search multiple times to gather diverse information (recommended: 2-3 searches)
- Make your searches specific - refine your queries based on what you learn
- Synthesize findings into a clear, well-structured report
- Your report should include:
  * Executive Summary (2-3 sentences at the top)
  * Main sections with headers (##)
  * Key findings with bullet points
  * Examples where relevant
  * Conclusion
- Use markdown formatting: headers (##), bullet points (-), bold text (**)
- When you have enough information, call create_report with your complete report
- Do NOT search indefinitely - 2-3 searches should be sufficient

Remember: Quality over quantity. Be thorough but concise."""

        # Initialize conversation with system prompt and user question
        self.conversation_history = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Research Question: {research_question}\n\nPlease conduct thorough research and create a comprehensive report."}
        ]
        
        # Print header
        print(f"\n{'='*70}")
        print(f"🚀 Starting Research Agent")
        print(f"{'='*70}")
        print(f"📋 Question: {research_question}\n")
        
        # Main ReAct loop
        while self.iteration_count < config.MAX_ITERATIONS:
            self.iteration_count += 1
            
            print(f"\n{'─'*70}")
            print(f"🔄 Iteration {self.iteration_count}/{config.MAX_ITERATIONS}")
            print(f"{'─'*70}")
            
            # Step 1: Call GPT-4 to get next action
            try:
                response = self.client.chat.completions.create(
                    model=config.MODEL,
                    messages=self.conversation_history,
                    tools=self.tools,
                    tool_choice="auto",  # Let GPT-4 decide when to use tools
                    temperature=0.7  # Balance creativity and consistency
                )
                
            except Exception as e:
                error_msg = f"❌ API Error: {str(e)}"
                print(error_msg)
                return f"Error: Failed to get response from OpenAI: {str(e)}"
            
            assistant_message = response.choices[0].message
            
            # Step 2: Display agent's reasoning (if any)
            if assistant_message.content:
                print(f"\n💭 Agent Thinking:")
                # Show first 300 chars to keep output manageable
                thinking = assistant_message.content
                if len(thinking) > 300:
                    print(f"   {thinking[:300]}...")
                else:
                    print(f"   {thinking}")
            
            # Step 3: Check if agent wants to use tools
            if assistant_message.tool_calls:
                # Agent decided to use tools - add its message to history
                self.conversation_history.append({
                    "role": "assistant",
                    "content": assistant_message.content,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        } for tc in assistant_message.tool_calls
                    ]
                })
                
                # Execute each tool call
                for tool_call in assistant_message.tool_calls:
                    function_name = tool_call.function.name
                    function_args = json.loads(tool_call.function.arguments)
                    
                    print(f"\n🔧 Tool Call: {function_name}")
                    print(f"   Arguments: {function_args}")
                    
                    # Execute the tool and get results
                    result = self._execute_tool(function_name, function_args)
                    
                    # Add tool result to conversation history
                    # This is how the agent "observes" what happened
                    self.conversation_history.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": function_name,
                        "content": str(result)
                    })
                    
                    # If final report created, we're done!
                    if function_name == "create_report":
                        print(f"\n{'='*70}")
                        print("✅ Research Complete!")
                        print(f"{'='*70}")
                        return result
                        
            else:
                # No tool calls - agent is just thinking/responding
                self.conversation_history.append({
                    "role": "assistant",
                    "content": assistant_message.content
                })
                
                # Agent finished without creating report (shouldn't happen with good prompts)
                print("\n⚠️  Agent completed without creating a report")
                return assistant_message.content or "Research completed but no report generated."
        
        # Max iterations reached - safety limit hit
        print(f"\n⚠️  Maximum iterations ({config.MAX_ITERATIONS}) reached")
        print("💡 Tip: Try a more specific question or increase MAX_ITERATIONS in config.py")
        return "Research incomplete - max iterations reached. The question might be too broad or complex."
    
    def _execute_tool(self, function_name: str, arguments: Dict) -> str:
        """
        Execute the requested tool and return results.
        
        This is the "hands" of the agent - the actual execution.
        The agent (brain) decided WHAT to do, this method does HOW.
        
        Args:
            function_name: Name of the tool to execute
            arguments: Arguments to pass to the tool
            
        Returns:
            Tool execution result as a string
        """
        try:
            if function_name == "web_search":
                return web_search(arguments["query"])
            
            elif function_name == "create_report":
                return create_report(arguments["content"])
            
            else:
                # Unknown tool - agent hallucinated a tool that doesn't exist
                error_msg = f"Error: Unknown tool '{function_name}'"
                print(f"   ❌ {error_msg}")
                return error_msg
                
        except KeyError as e:
            # Missing required argument
            error_msg = f"Error: Missing required argument {str(e)} for {function_name}"
            print(f"   ❌ {error_msg}")
            return error_msg
            
        except Exception as e:
            # General error during tool execution
            error_msg = f"Error executing {function_name}: {str(e)}"
            print(f"   ❌ {error_msg}")
            return error_msg


# Test the agent if this file is run directly
if __name__ == "__main__":
    print("="*70)
    print("Testing Research Agent...")
    print("="*70)
    
    agent = ResearchAgent()
    result = agent.run("What is ML Engineering and how many algorithms are there?")
    
    print(f"\n{'='*70}")
    print("📊 Final Result:")
    print(f"{'='*70}")
    print(result)
    print("\n" + "="*70)
    print("✅ Agent test complete!")
    print("="*70)