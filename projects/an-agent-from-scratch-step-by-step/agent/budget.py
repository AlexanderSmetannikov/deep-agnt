def cost_micros(input_tokens, output_tokens, price_in, price_out):
    return int(round(input_tokens * price_in + output_tokens * price_out))


class Budget:
    calls = 0
    tokens = 0
    def __init__(self):
        self.calls = 0
        self.tokens = 0

    def record(self, input_tokens, output_tokens):
        self.calls += 1
        self.tokens += (input_tokens + output_tokens)


def exceeded(budget, max_calls=None, max_tokens=None):
    if max_calls != None and budget.calls > max_calls:
        return "calls: {N} of {M}".format(N = budget.calls, M = max_calls)
    elif max_tokens != None and budget.tokens > max_tokens:
        return "tokens: {N} of {M}".format(N = budget.tokens, M = max_tokens)
    else:
        return None


def check_budget(budget, max_calls=None, max_tokens=None):
    message = exceeded(budget, max_calls=max_calls, max_tokens=max_tokens)
    if message:
        raise BudgetExceeded(message)
    return None
