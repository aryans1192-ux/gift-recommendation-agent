# Workflow diagram

```
                        +---------------------+
                        |  contact JSON input |
                        +----------+----------+
                                   |
                                   v
                        +---------------------+
                        |   profile_analyzer  |
                        | (LLM: 3-4 sentences)|
                        +----------+----------+
                                   |
                                   v
                        +---------------------+
                        |  signal_extractor   |
                        |  strong / weak      |
                        +----------+----------+
                                   |
                                   v
                        +---------------------+
                        |  guardrail_filter   |
                        | drop sensitive      |
                        +----------+----------+
                                   |
                                   v
                        +---------------------+
                        |  qurey_generator    |
                        |  3-5 search queries |
                        +----------+----------+
                                   |
                                   v
                        +---------------------+
                        |   product_search    |
                        |  Tavily / DDG       |
                        +----------+----------+
                                   |
                                   v
                        +---------------------+
                        | product_validator   |
                        | rules + budget + FX |
                        +----------+----------+
                                   |
                                   v
                        +---------------------+
                        |   ranking_engine    |
                        | LLM top 3 + reason  |
                        +----------+----------+
                                   |
                                   v
                        +---------------------+
                        | message_generator   |
                        | note per gift       |
                        +----------+----------+
                                   |
                                   v
                        +---------------------+
                        |    critic_agent     |
                        | quality review      |
                        +----------+----------+
                                   |
                          +--------+--------+
                          | regen signals?  |
                          | regen queries?  |
                          +--------+--------+
                          |yes     |no
                  +-------+        |
                  |                v
                  |     +---------------------+
                  |     |   human_review      |
                  |     | pending_review      |
                  |     +----------+----------+
                  |                |
                  v                v
            (loop back)   +---------------------+
                          |   assemble_output   |
                          | structured bundle   |
                          +----------+----------+
                                     |
                                     v
                          +---------------------+
                          |   reviewer action   |
                          | approve / edit /    |
                          | reject / regenerate |
                          +---------------------+
```
