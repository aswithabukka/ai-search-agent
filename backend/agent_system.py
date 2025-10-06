import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from typing import List, Dict, Any, Optional
from datetime import datetime
import asyncio
from langchain_openai import ChatOpenAI
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain.callbacks.base import BaseCallbackHandler

from cache_manager import CacheManager


class ReasoningCallbackHandler(BaseCallbackHandler):
    """Callback handler to capture reasoning steps."""
    
    def __init__(self):
        self.reasoning_steps = []
    
    def on_agent_action(self, action, **kwargs):
        self.reasoning_steps.append(f"Action: {action.tool} - {action.tool_input}")
    
    def on_agent_finish(self, finish, **kwargs):
        self.reasoning_steps.append(f"Final Answer Generated")


class IntelligentAgent:
    """
    Intelligent Agent System with multi-step workflows:
    - Web search and retrieval
    - Routing (query classification)
    - Reflection (self-critique)
    - Voting (multiple answer generation and selection)
    """
    
    def __init__(self, cache_manager: Optional[CacheManager] = None):
        self.cache_manager = cache_manager
        
        # Initialize LLM
        self.llm = ChatOpenAI(
            model="gpt-4-turbo-preview",
            temperature=0.7,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        # Initialize search tool
        self.search_tool = TavilySearchResults(
            max_results=5,
            api_key=os.getenv("TAVILY_API_KEY")
        )
        
        # Initialize tools
        self.tools = [self.search_tool]
        
        # Create agent prompt
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an intelligent research assistant similar to Perplexity AI.
Your goal is to answer user questions accurately by:
1. Searching the web for relevant, up-to-date information
2. Analyzing and synthesizing information from multiple sources
3. Providing well-cited, accurate answers
4. Being transparent about uncertainty

Always cite your sources and provide URLs when possible.
If information is uncertain or conflicting, acknowledge this."""),
            MessagesPlaceholder(variable_name="chat_history", optional=True),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        # Create agent
        self.agent = create_openai_functions_agent(self.llm, self.tools, self.prompt)
        self.agent_executor = AgentExecutor(
            agent=self.agent,
            tools=self.tools,
            verbose=True,
            max_iterations=5,
            return_intermediate_steps=True
        )
    
    async def route_query(self, question: str) -> str:
        """
        Route the query to determine the type of question.
        Returns: 'factual', 'analytical', 'opinion', 'current_events'
        """
        routing_prompt = f"""Classify the following question into one of these categories:
- factual: Questions asking for specific facts or data
- analytical: Questions requiring analysis or comparison
- opinion: Questions asking for opinions or recommendations
- current_events: Questions about recent news or events

Question: {question}

Respond with only the category name."""
        
        response = await self.llm.ainvoke([HumanMessage(content=routing_prompt)])
        return response.content.strip().lower()
    
    async def search_and_retrieve(self, question: str) -> List[Dict[str, Any]]:
        """Search the web and retrieve relevant information."""
        try:
            results = self.search_tool.invoke({"query": question})
            
            # Format results
            formatted_results = []
            for idx, result in enumerate(results):
                formatted_results.append({
                    "title": result.get("title", f"Source {idx + 1}"),
                    "url": result.get("url", ""),
                    "snippet": result.get("content", ""),
                    "relevance_score": result.get("score", 0.5)
                })
            
            return formatted_results
        except Exception as e:
            print(f"Search error: {e}")
            return []
    
    async def generate_answer(self, question: str, sources: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate an answer based on the question and sources."""
        callback_handler = ReasoningCallbackHandler()
        
        # Prepare context from sources
        context = "\n\n".join([
            f"Source: {s['title']}\nURL: {s['url']}\nContent: {s['snippet']}"
            for s in sources
        ])
        
        # Generate answer
        enhanced_question = f"""Question: {question}

Available Sources:
{context}

Please provide a comprehensive answer citing the sources above."""
        
        try:
            result = await self.agent_executor.ainvoke(
                {"input": enhanced_question},
                {"callbacks": [callback_handler]}
            )
            
            return {
                "answer": result["output"],
                "reasoning_steps": callback_handler.reasoning_steps,
                "intermediate_steps": result.get("intermediate_steps", [])
            }
        except Exception as e:
            print(f"Answer generation error: {e}")
            return {
                "answer": f"I encountered an error while generating the answer: {str(e)}",
                "reasoning_steps": ["Error occurred during processing"],
                "intermediate_steps": []
            }
    
    async def reflect_on_answer(self, question: str, answer: str, sources: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Reflect on the generated answer to improve quality and reduce hallucinations.
        """
        reflection_prompt = f"""You are a critical reviewer. Evaluate the following answer:

Question: {question}

Answer: {answer}

Available Sources: {len(sources)} sources

Please evaluate:
1. Accuracy: Is the answer factually correct based on the sources?
2. Completeness: Does it fully address the question?
3. Citation: Are sources properly referenced?
4. Clarity: Is the answer clear and well-structured?

Provide a score from 0-1 and suggest improvements if needed.
Format: {{"score": 0.X, "improvements": "...", "is_acceptable": true/false}}"""
        
        try:
            response = await self.llm.ainvoke([HumanMessage(content=reflection_prompt)])
            
            # Parse response (simplified - in production, use structured output)
            content = response.content
            
            # Extract score (simple heuristic)
            if "score" in content.lower():
                try:
                    score_str = content.split("score")[1].split(",")[0]
                    score = float(''.join(c for c in score_str if c.isdigit() or c == '.'))
                    if score > 1:
                        score = score / 10
                except:
                    score = 0.7
            else:
                score = 0.7
            
            is_acceptable = score >= 0.7 or "acceptable" in content.lower()
            
            return {
                "score": score,
                "improvements": content,
                "is_acceptable": is_acceptable
            }
        except Exception as e:
            print(f"Reflection error: {e}")
            return {"score": 0.7, "improvements": "", "is_acceptable": True}
    
    async def voting_mechanism(self, question: str, sources: List[Dict[str, Any]], num_candidates: int = 3) -> Dict[str, Any]:
        """
        Generate multiple candidate answers and vote on the best one.
        """
        candidates = []
        
        # Generate multiple candidate answers
        tasks = [self.generate_answer(question, sources) for _ in range(num_candidates)]
        results = await asyncio.gather(*tasks)
        
        for idx, result in enumerate(results):
            candidates.append({
                "id": idx,
                "answer": result["answer"],
                "reasoning_steps": result["reasoning_steps"]
            })
        
        # Vote on best answer
        voting_prompt = f"""You are a judge. Evaluate these {num_candidates} candidate answers to the question:

Question: {question}

Candidates:
{chr(10).join([f"{i+1}. {c['answer']}" for i, c in enumerate(candidates)])}

Select the best answer (1-{num_candidates}) based on accuracy, completeness, and clarity.
Respond with only the number."""
        
        try:
            response = await self.llm.ainvoke([HumanMessage(content=voting_prompt)])
            selected = int(''.join(c for c in response.content if c.isdigit())) - 1
            selected = max(0, min(selected, len(candidates) - 1))
        except:
            selected = 0
        
        return candidates[selected]
    
    async def process_query(
        self,
        question: str,
        use_reflection: bool = True,
        use_voting: bool = False,
        max_iterations: int = 3
    ) -> Dict[str, Any]:
        """
        Main entry point for processing a query with multi-step workflow.
        """
        reasoning_steps = []
        
        # Step 1: Route the query
        query_type = await self.route_query(question)
        reasoning_steps.append(f"Query classified as: {query_type}")
        
        # Step 2: Search and retrieve
        reasoning_steps.append("Searching web for relevant information...")
        sources = await self.search_and_retrieve(question)
        reasoning_steps.append(f"Found {len(sources)} relevant sources")
        
        # Step 3: Generate answer (with optional voting)
        if use_voting:
            reasoning_steps.append("Generating multiple candidate answers...")
            result = await self.voting_mechanism(question, sources)
            answer = result["answer"]
            reasoning_steps.extend(result["reasoning_steps"])
        else:
            reasoning_steps.append("Generating answer...")
            result = await self.generate_answer(question, sources)
            answer = result["answer"]
            reasoning_steps.extend(result["reasoning_steps"])
        
        # Step 4: Reflection (optional)
        confidence_score = 0.8
        if use_reflection:
            reasoning_steps.append("Reflecting on answer quality...")
            reflection = await self.reflect_on_answer(question, answer, sources)
            confidence_score = reflection["score"]
            
            # If not acceptable, regenerate
            iteration = 0
            while not reflection["is_acceptable"] and iteration < max_iterations:
                reasoning_steps.append(f"Refining answer (iteration {iteration + 1})...")
                result = await self.generate_answer(question, sources)
                answer = result["answer"]
                reflection = await self.reflect_on_answer(question, answer, sources)
                confidence_score = reflection["score"]
                iteration += 1
        
        return {
            "answer": answer,
            "sources": sources,
            "reasoning_steps": reasoning_steps,
            "confidence_score": confidence_score,
            "timestamp": datetime.utcnow().isoformat()
        }
