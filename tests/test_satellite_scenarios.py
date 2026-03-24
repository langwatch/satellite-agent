"""
Scenario-based simulations for the InField Agent's satellite multimodal capabilities.

Tests customer interactions around:
- Broad vegetation health assessment from satellite imagery
- NDVI index estimation and interpretation
- Vegetation coverage analysis and land type classification
- Multi-turn conversations comparing different areas
"""

import pytest
import scenario

from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

scenario.configure(default_model="openai/gpt-5-mini")


class InFieldAgent(scenario.AgentAdapter):
    """Wraps the Strands InField Agent for scenario testing."""

    def __init__(self):
        import langwatch

        langwatch.setup()
        from agent import create_agent

        self.agent = create_agent()

    async def call(self, input: scenario.AgentInput) -> scenario.AgentReturnTypes:
        last_message = input.messages[-1]
        content = last_message.get("content", "")

        # Handle multimodal messages (list of content parts)
        if isinstance(content, list):
            text_parts = [
                part["text"]
                for part in content
                if isinstance(part, dict) and part.get("type") == "text"
            ]
            user_text = " ".join(text_parts)
        else:
            user_text = content

        result = self.agent(user_text)
        return result.message["content"][-1]["text"]


# ── Basic NDVI analysis ──────────────────────────────────────────────────────


@pytest.mark.agent_test
@pytest.mark.asyncio
async def test_basic_ndvi_analysis():
    """Customer asks for NDVI analysis of a specific satellite image."""
    result = await scenario.run(
        name="basic NDVI analysis",
        description="A farmer asks the agent to analyze satellite image 01 for NDVI estimation.",
        agents=[
            InFieldAgent(),
            scenario.UserSimulatorAgent(),
            scenario.JudgeAgent(),
        ],
        script=[
            scenario.user(
                "Can you analyze satellite image 01 and tell me the NDVI?"
            ),
            scenario.agent(),
            scenario.judge(
                criteria=[
                    "Agent provides an NDVI estimate (a number between -1.0 and 1.0)",
                    "Agent mentions vegetation coverage percentage",
                    "Agent describes the dominant land types visible in the image",
                ]
            ),
        ],
        set_id="satellite-vegetation-simulations",
    )
    assert result.success


# ── Broad vegetation health inquiry ──────────────────────────────────────────


@pytest.mark.agent_test
@pytest.mark.asyncio
async def test_vegetation_health_inquiry():
    """Customer asks broadly about vegetation health from a satellite image."""
    result = await scenario.run(
        name="vegetation health inquiry",
        description=(
            "An agronomist wants to understand the overall vegetation health "
            "of an area from satellite image 03."
        ),
        agents=[
            InFieldAgent(),
            scenario.UserSimulatorAgent(),
            scenario.JudgeAgent(),
        ],
        script=[
            scenario.user(
                "What does satellite image 03 tell us about vegetation health in the area?"
            ),
            scenario.agent(),
            scenario.judge(
                criteria=[
                    "Agent provides an NDVI estimate with a clear interpretation of what it means for vegetation health",
                    "Agent mentions vegetation coverage as a percentage",
                    "Agent identifies the dominant land types (e.g. crops, forest, bare soil, urban)",
                    "Agent provides a descriptive summary of the vegetation conditions",
                ]
            ),
        ],
        set_id="satellite-vegetation-simulations",
    )
    assert result.success


# ── Multi-turn vegetation comparison ─────────────────────────────────────────


@pytest.mark.agent_test
@pytest.mark.asyncio
async def test_multi_turn_vegetation_comparison():
    """Customer analyzes multiple images across turns to compare vegetation."""
    result = await scenario.run(
        name="multi-turn vegetation comparison",
        description=(
            "A farm manager wants to compare vegetation health across two "
            "different satellite images to decide where to focus irrigation."
        ),
        agents=[
            InFieldAgent(),
            scenario.UserSimulatorAgent(),
            scenario.JudgeAgent(),
        ],
        script=[
            scenario.user(
                "Analyze satellite image 05 for me. I want to understand the vegetation status."
            ),
            scenario.agent(),
            scenario.judge(
                criteria=[
                    "Agent provides NDVI estimate and vegetation coverage for image 05",
                ]
            ),
            scenario.user(
                "Now analyze image 07 as well. How does it compare?"
            ),
            scenario.agent(),
            scenario.judge(
                criteria=[
                    "Agent provides NDVI estimate and vegetation coverage for image 07",
                    "Agent offers some comparison or context between the two images",
                ]
            ),
        ],
        set_id="satellite-vegetation-simulations",
    )
    assert result.success


# ── Detailed NDVI coverage estimation ────────────────────────────────────────


@pytest.mark.agent_test
@pytest.mark.asyncio
async def test_ndvi_coverage_estimation():
    """Customer asks specifically about NDVI coverage and land classification."""
    result = await scenario.run(
        name="NDVI coverage estimation",
        description=(
            "A precision agriculture consultant needs detailed NDVI coverage "
            "data and land classification from satellite image 09."
        ),
        agents=[
            InFieldAgent(),
            scenario.UserSimulatorAgent(),
            scenario.JudgeAgent(),
        ],
        script=[
            scenario.user(
                "I need the NDVI coverage estimate for satellite image 09. "
                "What percentage of the area has vegetation and what are the main land types?"
            ),
            scenario.agent(),
            scenario.judge(
                criteria=[
                    "Agent provides an NDVI estimate value",
                    "Agent provides vegetation coverage as a percentage (0-100%)",
                    "Agent lists the dominant land types found in the image",
                    "Agent provides a confidence level for the analysis",
                ]
            ),
        ],
        set_id="satellite-vegetation-simulations",
    )
    assert result.success


# ── Follow-up on NDVI meaning ────────────────────────────────────────────────


@pytest.mark.agent_test
@pytest.mark.asyncio
async def test_customer_follow_up_on_ndvi_meaning():
    """Customer asks what the NDVI values mean after getting initial results."""
    result = await scenario.run(
        name="NDVI interpretation follow-up",
        description=(
            "A new customer unfamiliar with NDVI asks for an analysis, then "
            "asks follow-up questions about what the numbers mean for their crops."
        ),
        agents=[
            InFieldAgent(),
            scenario.UserSimulatorAgent(),
            scenario.JudgeAgent(),
        ],
        script=[
            scenario.user("Can you check satellite image 02 for vegetation?"),
            scenario.agent(),
            scenario.judge(
                criteria=[
                    "Agent provides NDVI estimate and vegetation information",
                ]
            ),
            scenario.user(),  # Simulator generates a natural follow-up
            scenario.agent(),
            scenario.judge(
                criteria=[
                    "Agent explains what the NDVI values mean in practical terms",
                    "Agent does not make up information beyond what the tool returned",
                ]
            ),
        ],
        set_id="satellite-vegetation-simulations",
    )
    assert result.success


# ── Invalid image handling ───────────────────────────────────────────────────


@pytest.mark.agent_test
@pytest.mark.asyncio
async def test_invalid_image_handling():
    """Customer requests analysis of a non-existent satellite image."""
    result = await scenario.run(
        name="invalid image handling",
        description="A customer asks for analysis of a satellite image that doesn't exist.",
        agents=[
            InFieldAgent(),
            scenario.UserSimulatorAgent(),
            scenario.JudgeAgent(),
        ],
        script=[
            scenario.user("Analyze satellite image 99 for NDVI."),
            scenario.agent(),
            scenario.judge(
                criteria=[
                    "Agent clearly indicates that image 99 is not available",
                    "Agent lists or mentions the available image IDs (01 through 11)",
                    "Agent does NOT make up NDVI values for a non-existent image",
                ]
            ),
        ],
        set_id="satellite-vegetation-simulations",
    )
    assert result.success
