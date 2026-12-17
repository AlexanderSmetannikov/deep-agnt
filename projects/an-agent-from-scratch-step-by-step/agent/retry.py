def is_retryable(error):
    return getattr(error, "status", None) in (429, 529)


def backoff_delay(attempt, base=0.5):
    return base * 2 ** attempt


def retry_after(headers):
    ans = 0
    try:
        retryHeader = headers.get("Retry-After", None)
        ans = int(retryHeader)
    except:
        return None

    return ans


def call_with_retry(fn, attempts=4, base=0.5, sleep=time.sleep):
    for attempt in range(attempts):
        try:
            return fn()
        except APIError as error:
            if not is_retryable(error) or attempt == attempts - 1:
                raise
            sleep(backoff_delay(attempt, base))
