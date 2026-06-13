from app.nodes.signal_extractor import signal_extractor


def test_signal_extraction():

    state = {
        "contact": {
            "name": "John",
            "role": "VP Sales",
            "about": "Passionate about cricket and leadership",
            "recent_posts": [
                "Great cricket match this weekend",
                "Leadership is about influence"
            ]
        }
    }

    result = signal_extractor(state)

    print("\nFINAL RESULT:")
    print(result)

    assert result is not None