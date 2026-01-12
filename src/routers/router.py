from fastapi import APIRouter, Form,HTTPException,status,UploadFile,File
from fastapi.requests import Request
from fastapi.responses import PlainTextResponse, Response
 
from typing import Optional
 
# from src.utils.mail import send_summary_email_client
# from src.config.config import settings
from src.utils.logger import log_info,log_error
from src.config.config import settings
from src.utils.mail import send_report_card_email
import httpx
 
from langchain_ollama.llms import OllamaLLM
from langchain_core.prompts import PromptTemplate
# from langchain_community.chains import LLMChain
from langchain_core.output_parsers import StrOutputParser
import aiohttp
import csv
from io import StringIO
import asyncio
 
router = APIRouter()
 
@router.post("/initiate_qasmartz_call")
async def receive_qasmartz_data(
    phone_number: str = Form(...),
    user_name: str = Form(...)
):
    log_info(f"Received call data: phone_number={phone_number}, user_name={user_name}")
    async with aiohttp.ClientSession() as session:
        try:
            vapi_headers = {
                "Authorization": f"Bearer 30bad772-b517-440b-b174-683c4bf87d6e",
                "Content-Type": "application/json"
            }
           
            vapi_payload = {
                "assistantId": "6641a718-2ea4-48eb-85b2-601aedf53ecf",
                "phoneNumberId": "9fc8a43a-c3e1-406e-8600-5ce37927846f",
                "customer": {
                    "number": phone_number,
                    "name": user_name
                },
                "assistantOverrides": {
                    "variableValues": {
                        "name": user_name,
                    }
                }
            }
       
            async with session.post("https://api.vapi.ai/call",
                                    headers=vapi_headers,
                                    json=vapi_payload) as response:
                initiation_data = await response.json()
                call_id = initiation_data.get('id')
                if not call_id:
                    log_info(f"Failed to initiate call: {initiation_data}")
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Error initiating call. Please try again."
                    )
                return {
                    "message": "Call initiated successfully",
                    "call_id": call_id,
                    "phone_number": phone_number
                }
        except aiohttp.ClientError as e:
            log_info(f"Vapi API connection error: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Could not connect the call"
            )
        except Exception as e:
            log_info(f"Vapi call error: {e}")
            raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
 
@router.post("/call-status")
async def call_status(request: Request):
    data = await request.json()
 
    call_status = data.get("message", {}).get("type")
    if call_status == "end-of-call-report":
        log_info(f"The call status is: {call_status}")    
        print(f"The call status is: {call_status}")
       
        vapi_call_transcript = data.get("message", {}).get("transcript")
        vapi_call_summary = data.get("message", {}).get("analysis", {}).get("summary")
        vapi_caller_name = data.get("message",{}).get("assistant",{}).get("variableValues",{}).get("name")
        log_info(f"Call transcript: {vapi_call_transcript}+++++{vapi_caller_name}")
        print(f"Call transcript: {vapi_call_transcript}")
       
        llm = OllamaLLM(
            model = "llama3.1:8b",
            verbose=True,
            # format="json",
            # system="""
            #         You are a Talent Acquisition expert. Analyze interview transcripts against key HR competencies.
            #         Focus on: Leadership, Strategy, Operations, Candidate Experience, Tech/Analytics, Stakeholders, Compliance.
            #         """
                )
        prompt = PromptTemplate(
            input_variables=["transcript"],
            template="""
        You are an expert Human Resource instructor and evaluator specializing in Talent Acquisition for managerial roles. You will be given a transcript of a conversation between an AI interviewer and a candidate. Your task is to:
 
        1. Identify each question the AI asked in the transcript.
        2. For each question:
        - If the candidate did not respond, record “No response – not scored.”
        - If there is a response, assign a score from 0–5 and provide 2–3 bullet-point comments tied to the relevant HR competency.
        3. Use these seven categories to guide your scoring:
        - Leadership & Behavioral
        - Strategy & Planning
        - Operational Excellence
        - Candidate Experience & Employer Branding
        - Technology & Analytics
        - Stakeholder Management
        - Compliance & Policy
        4. Conclude with an **Overall Recommendation** (Hire / Maybe / No-hire) and a one-line rationale.
        5. If the transcript is too short and the candidate did not respond to any of the questions, respond with an “Overall Recommendation” of No-hire and a one-line rationale.
        Respond **only** with the completed Report Card—do not include your private reasoning.
 
        Here is the transcript:
        -----------------------------
        {transcript}
        -----------------------------
        """
        )
         
 
 
        # 3. Build the analysis chain
        ta_analysis_chain = (
        {"transcript": lambda x: x["transcript"]}
        | prompt
        | llm
        | StrOutputParser()
    )
        report_card = ta_analysis_chain.invoke({"transcript": vapi_call_transcript})
        log_info(f"Report Card: {report_card}")
        print(report_card)
        send_report_card_email(summary=vapi_call_summary, report_card=report_card,candidate_name=vapi_caller_name)
       
        log_info(f"Summary email sent")
       
        # return PlainTextResponse(content=, status_code=200)
    else:
        log_info(f"The call status is: {call_status}")