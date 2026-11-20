Phase 1 
1. Build a chat bot using streamlit
2. chatbot should handle memory using langchian framework
3. The short term memory should handle <SessionSpecific>
    3.1 Individual session
    3.2 Multiple Session
    3.3 Persona for every Multiple session 
    Following Persona should be addresses 
    1. Tech : For Developers, Architects 
    2. Business Leaders : Org level initiatives 
    3. HR : Human Resource, upskilling
    4. Managers : Delivery of the project, Timely delivery 

    The prompts for these persona should be defined inside the prompts.md which should be leveraged by the LLM before responding to the user query

How to Wirte a Prompt
1. It should have Goal
2. Action and Instruction
3. Evaluation of result

Design Consideration:
In the Stremlit Sidebar: 
1. user should have option to select the model of its choice
2. The scripts should use Pydantic Schema to manage the Input/Ouput Structure
3. In case user clicks clear chat , have a button to clear the current session
4. use .env file in the workspace for credentials 

Assumptions: Use necessary assumptions for completion of the prototype 

Choice of Environment: I will be executing code on crewenv [custom environment] using conda activate in a dedicated terminal

Developement Space: Design phase 1 under @phase1 - /Users/sam/Desktop/VScode/LLM/AAI/AgenticAI-2025/AI-2026/Week12/phase1

