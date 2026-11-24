# Contributing

Keep this prototype small enough to explain. Use fictional test data and make one clear change at a time.

1. Describe the problem and affected requirement in an issue or commit message.
2. Keep domain rules in `backflow/domain.py`, model integration in `backflow/ai.py`, HTTP concerns in `backflow/http.py` and browser interactions in `public/`.
3. Add meaningful tests when a change affects rules, persistence or failures. Run `python -m unittest discover -s tests -v`.
4. Run the application with a separate test database and check the affected UI flow. For AI changes, record the model tag, sample, actual result and limits without committing customer data.
5. Update the UML, traceability and report when behavior changes. Record material AI assistance and rejected suggestions.

Never commit database files, credentials, API keys, model weights or personal/customer data. Changing a role name or actor field does not add authentication. A deployment beyond loopback needs a separate production design and review.
