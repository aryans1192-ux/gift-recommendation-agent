from app.services.groq_service import groq_service


def test_groq():

    result = groq_service.invoke(
        "Reply with only: Connected"
    )

    print(result)