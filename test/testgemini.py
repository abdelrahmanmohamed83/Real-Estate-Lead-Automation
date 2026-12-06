import time
from app.services.llm_service import structured_llm

message = """
I want to buy a 2-bedroom apartment in cairo.
My budget is 5 million EGP.
I want to move in within 2 months.
"""

start = time.time()

result = structured_llm.invoke(
    f"Extract the real estate requirements:\n{message}"
)

end = time.time()

print(result.model_dump())
print(f"Response time: {end - start:.2f} seconds")