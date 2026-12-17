
from app.core.llm_service import generate_answer


context = """
The CV mentions Canva, Figma, Adobe Photoshop,
and CapCut as design tools.
"""

question = "Which design tools are mentioned in the CV?"

answer = generate_answer(
    context=context,
    question=question
)

print("\nGroq AI Response:")
print(answer)
