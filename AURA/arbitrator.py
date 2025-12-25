def decide(intent):
    t = intent["type"]

    if t == "KNOWLEDGE":
        return "ANSWER"

    if t == "FILE":
        return "FILEOPS"

    if t == "COMMUNICATION":
        return "WHATSAPP"

    if t == "MEDIA":
        return "MEDIA"

    if t == "APP":
        return "APP"

    if t == "MULTI":
        return "CHAIN"

    return "UNKNOWN"
