def parse_trace_line(line):
    if not line.startswith("["):
        return None
    end = line.index("]")

    return int(line[1:end]), line[end + 1:].strip()


def turn_stats(summary):
    turns = {}
    for line in summary.splitlines():
        parsed = parse_trace_line(line)
        if parsed is None:
            continue
        n, rest = parsed
        if n not in turns:
            turns[n] = {"turn": n, "stop": None, "in": 0, "out": 0, "errors": 0}
        if rest.startswith("stop="):
            fields = dict(part.split("=", 1) for part in rest.split())
            turns[n]["stop"] = fields["stop"]
            turns[n]["in"] = int(fields["in"])
            turns[n]["out"] = int(fields["out"])
        elif rest.startswith("> tool_result error"):
            turns[n]["errors"] += 1
    return list(turns.values())


def first_error_turn(summary):
    for d in turn_stats(summary):
        if d["errors"] > 0:
            return d["turn"]

    return None


def total_calls(summary):
    lines = summary.strip().splitlines()
    if not lines or not lines[-1].startswith("total calls="):
        return 0
    return int(lines[-1].split("total calls=", 1)[1].split()[0])


def grade_run(expected, actual, summary):
    passed = (
        expected is not None
        and actual is not None
        and expected.strip().lower() == actual.strip().lower()
    )
    return {
        "passed": passed,
        "calls": total_calls(summary),
        "first_bad_turn": first_error_turn(summary),
    }


def pass_rate(results):
    good = len([d for d in results if d["passed"] == True])
    try:
        return round(good / len(results), 2)
    except:
        return 0.0
