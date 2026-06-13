from app.nodes.guardrail_filter import (
    guardrail_filter
)


def test_guardrails():

    state = {
        "strong_signals": [
            "Cricket",
            "Leadership",
            "Christianity",
            "Diabetes"
        ],
        "weak_signals": [
            "Books"
        ]
    }

    result = guardrail_filter(
        state
    )

    print(
        "\nFINAL RESULT:"
    )

    print(result)

    assert result is not None