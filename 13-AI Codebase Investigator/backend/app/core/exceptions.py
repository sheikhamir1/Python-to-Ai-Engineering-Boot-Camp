class AppError(Exception):
    def __init__(self, code: str, message: str, status_code: int = 400):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)
class NotFoundError(AppError):
    def __init__(self, code: str, message: str):
        super().__init__(code, message, status_code=404)
class UnauthorizedError(AppError):
    def __init__(self, code: str = "UNAUTHORIZED", message: str = "Not authenticated."):
        super().__init__(code, message, status_code=401)
class ForbiddenError(AppError):
    def __init__(self, code: str = "FORBIDDEN", message: str = "Access denied."):
        super().__init__(code, message, status_code=403)
class ValidationError(AppError):
    def __init__(self, code: str = "VALIDATION_ERROR", message: str = "Invalid request."):
        super().__init__(code, message, status_code=422)