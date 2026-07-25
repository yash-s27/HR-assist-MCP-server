from mcp.server.fastmcp import FastMCP
from hrms import *
from utils import seed_services
from typing import Dict
from emails import EmailSender
import os
from dotenv import load_dotenv

load_dotenv()

employee_manager = EmployeeManager()
leave_manager = LeaveManager()
ticket_manager = TicketManager()
meeting_manager = MeetingManager()
email_sender = EmailSender(
    smtp_server="smtp.gmail.com",
    port=587,
    username=os.getenv("EMAIL"),
    password=os.getenv("EMAIL_PASS"),
    use_tls=True
)

seed_services(employee_manager, leave_manager, meeting_manager, ticket_manager)

mcp = FastMCP("hr-assistant")
# mcp --> tools, resources(knowledge), prompts

@mcp.tool()
def add_employee(emp_name :str, manager_id :str, email :str) -> str:
    """
    Add new employee to the hrms system
    :param emp_name :takes new employee name
    :param manager_id :takes the manager id
    returns: Confirmation message"""
    emp = EmployeeCreate(
        emp_id=employee_manager.get_next_emp_id(),
        name = emp_name,
        manager_id=manager_id,
        email=email
    )
    employee_manager.add_employee(emp)
    return f"Employee {emp_name} added successfully"

@mcp.tool()
def get_employee_details(name: str) -> Dict[str,str]:
    """
    Get the employee details by name
    :param name: Name of the employee
    returns employee ID or Manager ID"""

    matches = employee_manager.search_employee_by_name(name)
    if len(matches)==0:
        raise ValueError(f"No employee named : {name} found")
    emp_id =matches[0]

    emp_details =  employee_manager.get_employee_details(emp_id)
    return emp_details

@mcp.tool()
def send_email(subject: str, body: str, to_email : List[str], html :bool = False):
    email_sender.send_email(
        subject=subject,
        body=body,
        to_emails=to_email,
        from_email=email_sender.username,
        html=html
    )
    return "Email sent successfully"


@mcp.tool()
def create_ticket(emp_id :str, item :str, reason :str):
    """
    Create ticket for buying items for the employee
    :param emp_name: Nane of the employee
    :param item: Item Requested(example: Laptop or ID)
    :param reason: reason for the request
    returns : Confiramtion of Ticket Genrated"""
    ticket_req = TicketCreate(
        emp_id = emp_id,
        item = item,
        reason = reason
    )
    return ticket_manager.create_ticket(ticket_req)

@mcp.tool()
def update_ticket_status(ticket_id :str, status :str):
    """
    Update the status of the ticket
    :param emp_id: Id od the employee
    :status : Status od the ticket
    returns : Confirmation message """

    updated_ticket_satus = TicketStatusUpdate(status=status)
    return ticket_manager.update_ticket_status(updated_ticket_satus, ticket_id)

@mcp.tool()
def list_ticket(emp_id :str, status :str):
    """
    Get the list of the tickets
    :param emp_id: Id of employee
    :param status: status of the ticket(optional)
    :returns : list of the tickets"""
    return ticket_manager.list_tickets(
    employee_id=emp_id,
    status=status
    )

@mcp.tool()
def schedule_meeting(emp_id :str, meeting_datetime :datetime, topic :str) -> str:
    """
    Schedule a meeting for an employee,
    :param emp_id: ID of the employee
    :param meeting_datetime : Date and time of the meeting in python datetime format
    :param topic: Topic of the meeting
    :returns : Confirmation Message
    """
    create_meeting = MeetingCreate(
        emp_id=emp_id,
        meeting_dt=meeting_datetime,
        topic = topic
    )
    return meeting_manager.schedule_meeting(create_meeting)

@mcp.tool()
def get_meetings(emp_id :str) -> str:
    """
    Get the list of meetings scheduled for employee
    :param emp_id: ID of the employee
    :returns: List of the Meetings"""
    return meeting_manager.get_meetings(
        employee_id=emp_id
        )


@mcp.tool()
def cancel_meetings(emp_id :str, meeting_date :datetime, topic :str) -> str:
    """
    Cnacel a scheduled meeting of an employee
    :param emp_id: ID of an employee
    :meeting_date : Dateand time of the meeting in python datetime format
    :topic : Topic of the meeting(optional)
    returns :Confirmation Message"""
    meeting_details = MeetingCancelRequest(
        emp_id=emp_id,
        meeting_dt=meeting_date,
        topic=topic
    )
    return meeting_manager.cancel_meeting(meeting_details)

@mcp.tool()
def get_employee_leaves(emp_id :str) -> str:
    """
    Get the leave balance of an Employee
    :param emp_id: Id of an employee
    :retuns : Remaning or the total number of leaves employee have or left
    """
    return leave_manager.get_leave_balance(
        employee_id=emp_id
        )

@mcp.tool()
def apply_leaves(emp_id :str, leave_dates :list) ->str:
    """
    Apply for leaves for the employee
    :param emp_id: ID of an employee
    :leave_dates : List of leave Dates
    :returns : Leave application status message"""

    leave_request = LeaveApplyRequest(
        emp_id=emp_id,
        leave_dates=leave_dates
    )
    return leave_manager.apply_leave(leave_request)

@mcp.tool()
def get_leave_history(emp_id :str) -> str:
    """
    Get the history of leaves of an Employee
    :param emp_id: Id of an Employee
    :returns : Leaves history messsage"""
    return leave_manager.get_leave_history(
        employee_id=emp_id
    )

@mcp.prompt('onboard_new_employee')
def onboard_new_employee(employee_name :str ,manager_name :str):
    return f'''
    Onboard a new employee with a following details:
    - Name : {employee_name}
    - Mnager Name : {manager_name}
    steps to follow :
    - Add the employee to the hrms system
    -Send a welcome email to the employee with the login credientias.(Format : employee@test.com)
    - Notify thr manager about the new employee onboarding
    - Raise tickets for a new laptop, id card, and other necessary item.
    - Schedule an introductory meeting between the employee and manager
    '''

if __name__ == "__main__":
    mcp.run(transport="stdio")
