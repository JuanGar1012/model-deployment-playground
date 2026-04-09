class AppError(Exception):
    status_code = 500
    error_code = "internal_error"

    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


class ConfigurationError(AppError):
    status_code = 500
    error_code = "configuration_error"


class ModelNotFoundError(AppError):
    status_code = 404
    error_code = "model_not_found"


class BackendNotAvailableError(AppError):
    status_code = 503
    error_code = "backend_not_available"


class InferenceExecutionError(AppError):
    status_code = 502
    error_code = "inference_execution_error"
