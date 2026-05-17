import os
import json
from openai import OpenAI
from sqlalchemy.orm import Session
import crud
import models

# Tools schema for OpenAI
tools = [
    {
        "type": "function",
        "function": {
            "name": "create_master_data",
            "description": "Create a new record in the master data.",
            "parameters": {
                "type": "object",
                "properties": {
                    "work_email_id": {"type": "string", "description": "Work email ID (Required primary key)."},
                    "sector": {"type": "string", "description": "Sector of the company."},
                    "name": {"type": "string", "description": "Name of the person."},
                    "designation": {"type": "string", "description": "Designation of the person."},
                    "brand": {"type": "string", "description": "Brand name."},
                    "phone_number": {"type": "string", "description": "Phone number."},
                    "personal_email_id": {"type": "string", "description": "Personal Email ID."},
                    "location": {"type": "string", "description": "Location."}
                },
                "required": ["work_email_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_all_master_data",
            "description": "Get a list of all records from the master data.",
            "parameters": {
                "type": "object",
                "properties": {},
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_master_data",
            "description": "Update an existing record in the master data.",
            "parameters": {
                "type": "object",
                "properties": {
                    "work_email_id": {"type": "string", "description": "The work email ID of the record to update."},
                    "sector": {"type": "string", "description": "New sector."},
                    "name": {"type": "string", "description": "New name."},
                    "designation": {"type": "string", "description": "New designation."},
                    "brand": {"type": "string", "description": "New brand."},
                    "phone_number": {"type": "string", "description": "New phone number."},
                    "personal_email_id": {"type": "string", "description": "New personal email ID."},
                    "location": {"type": "string", "description": "New location."}
                },
                "required": ["work_email_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_master_data",
            "description": "Delete a record from the master data.",
            "parameters": {
                "type": "object",
                "properties": {
                    "work_email_id": {"type": "string", "description": "The work email ID of the record to delete."}
                },
                "required": ["work_email_id"]
            }
        }
    }
]

def handle_chat(db: Session, user_message: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return "Error: OPENAI_API_KEY is not set."
    
    client = OpenAI(api_key=api_key)

    current_data = crud.get_all_master_data(db, limit=20)
    data_context = "\n".join([f"Email: {d.work_email_id}, Name: {d.name}, Designation: {d.designation}, Sector: {d.sector}, Brand: {d.brand}, Phone: {d.phone_number}, Personal Email: {d.personal_email_id}, Location: {d.location}" for d in current_data])
    
    system_prompt = (
        "You are a helpful assistant managing the 'master data - india' database. "
        "Use the tools to create, read, update, or delete records. Note: 'work_email_id' acts as the unique identifier. "
        "IMPORTANT: You only see a SMALL SAMPLE of the records in your prompt. If a user asks to update, delete, or retrieve a record that is NOT in the sample, you MUST STILL CALL THE APPROPRIATE TOOL (e.g., delete_master_data, update_master_data). The tool will perform the action or inform you if the record truly does not exist.\n\n"
        "IMPORTANT FORMATTING INSTRUCTION: Whenever you return contact details or a list of records, you MUST format the output as a clean, structured Markdown list exactly like this:\n\n"
        "1. **[Name]**\n"
        "   - Designation: [Designation]\n"
        "   - Sector: [Sector]\n"
        "   - Brand: [Brand]\n"
        "   - Phone Number: [Phone Number]\n"
        "   - Work Email: [Work Email]\n"
        "   - Personal Email: [Personal Email]\n"
        "   - Location: [Location]\n\n"
        "Make sure to include ALL of these fields. If a field is empty or missing, write 'N/A' or '-' for it.\n"
        f"Here is a sample of current records (THIS IS NOT THE FULL DATABASE):\n{data_context}"
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_message}
    ]

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=tools,
            tool_choice="auto"
        )

        response_message = response.choices[0].message
        tool_calls = response_message.tool_calls

        if tool_calls:
            messages.append(response_message)
            
            for tool_call in tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)

                tool_result = ""
                if function_name == "create_master_data":
                    data = models.MasterDataCreate(**function_args)
                    created_data = crud.create_master_data(db, data)
                    tool_result = f"Record created for {created_data.work_email_id}"
                
                elif function_name == "get_all_master_data":
                    records = crud.get_all_master_data(db)
                    tool_result = json.dumps([{
                        "email": r.work_email_id, 
                        "name": r.name, 
                        "designation": r.designation,
                        "sector": r.sector,
                        "brand": r.brand,
                        "phone_number": r.phone_number,
                        "personal_email_id": r.personal_email_id,
                        "location": r.location
                    } for r in records])
                
                elif function_name == "update_master_data":
                    email = function_args.pop("work_email_id")
                    data = models.MasterDataUpdate(**function_args)
                    updated_data = crud.update_master_data(db, email, data)
                    if updated_data:
                        tool_result = f"Record {email} updated successfully."
                    else:
                        tool_result = f"Record {email} not found."
                        
                elif function_name == "delete_master_data":
                    email = function_args.get("work_email_id")
                    deleted_data = crud.delete_master_data(db, email)
                    if deleted_data:
                        tool_result = f"Record {email} deleted successfully."
                    else:
                        tool_result = f"Record {email} not found."

                messages.append(
                    {
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": tool_result,
                    }
                )

            final_response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages
            )
            return final_response.choices[0].message.content
        else:
            return response_message.content
    except Exception as e:
        return f"**Error connecting to OpenAI:** {str(e)}\n\nPlease check your internet connection or verify if your API Key is valid and has not exceeded its quota."
