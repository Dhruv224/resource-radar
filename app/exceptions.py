class AppException(Exception):
  """Base class for all exceptions in the application."""

  status_code = 500

  def __init__(self, message=None, status_code=None):
    super().__init__(message)
    if status_code is not None:
      self.status_code = status_code

class NotFoundException(AppException):
  status_code = 404


class DuplicateException(AppException):
  status_code = 409


class ValidationException(AppException):
  status_code = 422    