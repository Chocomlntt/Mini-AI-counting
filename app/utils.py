def parse_video_source(source: str):
    if source.isdigit():
        return int(source)
    return source