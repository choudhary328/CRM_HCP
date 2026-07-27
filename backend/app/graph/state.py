"""
LangGraph State definition for the HCP CRM AI Agent.
InteractionState extends MessagesState with form-specific fields.
"""
from typing import TypedDict, Optional, List, Any
from langgraph.graph import MessagesState


class FormData(TypedDict, total=False):
    """
    Typed dictionary representing the HCP interaction form state.
    All fields are optional since they populate incrementally.
    """
    hcp_name: Optional[str]
    interaction_type: Optional[str]
    interaction_date: Optional[str]
    interaction_time: Optional[str]
    attendees: Optional[List[str]]
    topics_discussed: Optional[str]
    materials_shared: Optional[List[str]]
    samples_distributed: Optional[List[str]]
    sentiment: Optional[str]
    outcomes: Optional[str]
    follow_up_actions: Optional[str]


class ToolLog(TypedDict):
    """Represents a single tool execution log entry."""
    tool_name: str
    status: str       # "running" | "success" | "error"
    input_summary: str
    output_summary: str
    timestamp: str


class InteractionState(MessagesState):
    """
    Complete state for the HCP CRM LangGraph agent.
    
    Extends MessagesState (which provides the 'messages' field with
    automatic message appending via Annotated[list, add_messages]).
    
    Additional fields:
        form_data: Current state of the HCP interaction form
        tool_logs: History of tool executions in this session
        current_interaction_id: Database ID if interaction was saved
        session_id: Unique session identifier
    """
    form_data: FormData
    tool_logs: List[ToolLog]
    current_interaction_id: Optional[int]
    session_id: Optional[str]


def get_empty_form_data() -> FormData:
    """Return an empty form data dictionary with all fields initialized to None."""
    return FormData(
        hcp_name=None,
        interaction_type=None,
        interaction_date=None,
        interaction_time=None,
        attendees=[],
        topics_discussed=None,
        materials_shared=[],
        samples_distributed=[],
        sentiment=None,
        outcomes=None,
        follow_up_actions=None,
    )
