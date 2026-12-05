def quiet(user, hour):
    start, end = user.get("quiet", (22, 7))
    return hour >= start or hour < end if start > end else start <= hour < end
