def environment_callback(request):
    """
    Return environment badge for admin header
    """
    import os
    env = os.environ.get('ENVIRONMENT', 'development')

    if env == 'production':
        return ["Production", "danger"]  # Red badge
    elif env == 'staging':
        return ["Staging", "warning"]  # Orange badge
    else:
        return ["Development", "info"]  # Blue badge