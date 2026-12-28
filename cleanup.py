import re


def clean(text):
    # Leave quoted speech, code and standalone acknowledgements alone.
    if any(c in text for c in '“”「」"') or re.fullmatch(r'[嗯呃，。！？\s]+', text):
        return text
    text = re.sub(r'(?<![打嗝])呃+(?!逆|嗝)[，, ]*', '', text)
    text = re.sub(r'(^|[，,。！？ ])嗯+[，, ]+(?=\S)', r'\1', text)
    text = re.sub(r'(^|[，,。！？ ])(?:那个|就是说|就是)[，, ]+(?=我|你|我们|帮我|请)', r'\1', text)
    text = re.sub(r'(?<![\w./])(?:um+|uh+),? +(?!huh\b)(?=[a-z])', '', text, flags=re.I)
    text = re.sub(r'(我觉得|我想|我们|帮我|然后|那个|就是|我|你)(?:[，, ]*\1)+', r'\1', text)
    return text.strip()
