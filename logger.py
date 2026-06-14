from colorama import Fore, Style


def log_info(message: str):
    """Log info message with color"""
    print(f"{Fore.LIGHTBLUE_EX}ℹ️  {message}{Style.RESET_ALL}")


def log_success(message: str):
    """Log success message in green"""
    print(f"{Fore.LIGHTGREEN_EX}ℹ️  {message}{Style.RESET_ALL}")


def log_error(message: str):
    """Log error message in red"""
    print(f"{Fore.LIGHTRED_EX}ℹ️  {message}{Style.RESET_ALL}")


def log_warning(message: str):
    """Log warning message in yellow"""
    print(f"{Fore.LIGHTYELLOW_EX}ℹ️  {message}{Style.RESET_ALL}")


def log_user_prompt_begin():
    """Begin user prompt"""
    print(f"{Fore.WHITE}{Style.BRIGHT}YOU > ", end="")


def log_user_prompt_end():
    """End user prompt"""
    print(Style.RESET_ALL, end="")


def log_alfred(message: str):
    """Log user message"""
    print(f"{Fore.YELLOW}{Style.BRIGHT}ALFRED > {message}{Style.RESET_ALL}")


def log_alfred_thinking(message: str):
    """Log user message"""
    print(f"{Fore.BLUE}{Style.DIM}{message}{Style.RESET_ALL}")
