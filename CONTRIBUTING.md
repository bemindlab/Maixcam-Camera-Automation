# Contributing to MaixCAM Automation

Thank you for your interest in contributing to MaixCAM Automation! This document provides guidelines and instructions for contributing.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How to Contribute](#how-to-contribute)
- [Development Setup](#development-setup)
- [Coding Standards](#coding-standards)
- [Commit Messages](#commit-messages)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Features](#suggesting-features)

## Code of Conduct

This project adheres to a Code of Conduct that all contributors are expected to follow. Please read [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before contributing.

## Getting Started

1. Fork the repository on GitHub
2. Clone your fork locally:
   ```bash
   git clone https://github.com/yourusername/maixcam-automation.git
   cd maixcam-automation
   ```
3. Add the upstream repository:
   ```bash
   git remote add upstream https://github.com/original/maixcam-automation.git
   ```
4. Create a new branch for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## How to Contribute

### Types of Contributions

We welcome various types of contributions:

- **Bug fixes**: Fix issues in existing code
- **New features**: Add new functionality
- **Documentation**: Improve or add documentation
- **Examples**: Add new example use cases
- **Tests**: Improve test coverage
- **Performance**: Optimize existing code
- **Refactoring**: Improve code quality without changing functionality

## Development Setup

### Hardware Requirements

- MaixCAM Pro device
- USB cable for connection
- Network access for SSH

### Software Requirements

- Python 3.x
- MaixPy IDE (optional)
- SSH client

### Local Testing

1. Upload your changes to the MaixCAM Pro device:
   ```bash
   scp -r maixcam-automation root@<device-ip>:/root/
   ```

2. SSH into the device:
   ```bash
   ssh root@<device-ip>
   ```

3. Run tests:
   ```bash
   cd /root/maixcam-automation
   python main.py
   ```

## Coding Standards

### Python Style Guide

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guide
- Use 4 spaces for indentation (not tabs)
- Maximum line length: 100 characters
- Use meaningful variable and function names

### Code Organization

- Keep functions focused on a single task
- Use docstrings for classes and functions:
  ```python
  def detect_objects(frame, threshold=0.5):
      """
      Detect objects in the given frame.

      Args:
          frame: Input image frame
          threshold: Confidence threshold (default: 0.5)

      Returns:
          list: Detected objects with bounding boxes
      """
      pass
  ```

### Type Hints

Use type hints where appropriate:

```python
from typing import List, Dict, Optional

def process_detections(detections: List[Detection]) -> Dict[str, int]:
    """Process detection results."""
    pass
```

### Error Handling

- Use specific exception types
- Provide meaningful error messages
- Clean up resources properly:
  ```python
  try:
      camera = CameraManager(settings)
      # ... processing
  except CameraError as e:
      print(f"Camera error: {e}")
  finally:
      camera.release()
  ```

## Commit Messages

### Format

Use the following format for commit messages:

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

### Examples

```
feat(detector): add support for custom YOLOv8 models

- Implement YOLOv8 model loader
- Add configuration options for YOLOv8
- Update documentation

Closes #123
```

```
fix(camera): resolve memory leak in frame capture

The frame buffer was not being released properly after
each capture, causing memory usage to grow over time.

Fixes #456
```

## Pull Request Process

### Before Submitting

1. **Update your fork**:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Test your changes**:
   - Ensure code runs on MaixCAM Pro
   - Verify no new bugs introduced
   - Test edge cases

3. **Update documentation**:
   - Update README.md if needed
   - Add docstrings to new functions
   - Update CHANGELOG.md

4. **Commit your changes**:
   ```bash
   git add .
   git commit -m "feat: your feature description"
   ```

5. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

### Submitting Pull Request

1. Go to the original repository on GitHub
2. Click "New Pull Request"
3. Select your fork and branch
4. Fill out the PR template:

```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Performance improvement
- [ ] Code refactoring

## Testing
How has this been tested?

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Changes tested on MaixCAM Pro device
- [ ] No breaking changes (or documented if unavoidable)
```

### Review Process

1. Maintainers will review your PR
2. Address any requested changes
3. Once approved, your PR will be merged
4. Your contribution will be acknowledged in CHANGELOG.md

## Reporting Bugs

### Before Reporting

- Check existing issues to avoid duplicates
- Test on latest version
- Gather relevant information

### Bug Report Template

```markdown
## Bug Description
Clear description of the bug

## Steps to Reproduce
1. Step one
2. Step two
3. Step three

## Expected Behavior
What should happen

## Actual Behavior
What actually happens

## Environment
- MaixCAM Pro firmware version:
- Python version:
- Model used:
- Configuration:

## Additional Context
Screenshots, logs, or other relevant information
```

## Suggesting Features

### Feature Request Template

```markdown
## Feature Description
Clear description of the proposed feature

## Use Case
Why is this feature needed?

## Proposed Solution
How should this feature work?

## Alternatives Considered
Other approaches you've considered

## Additional Context
Mockups, examples, or references
```

## Development Guidelines

### Adding New Detectors

When adding a new detector class:

```python
# src/new_detector.py
from config.settings import Settings
from typing import List

class NewDetector:
    """Detector for specific use case."""

    def __init__(self, settings: Settings):
        """Initialize detector with settings."""
        self._settings = settings
        self._model = None
        self._load_model()

    def _load_model(self) -> None:
        """Load detection model."""
        pass

    def detect(self, frame) -> List[Detection]:
        """Run detection on frame."""
        pass
```

### Adding New Actions

When adding a new action handler:

```python
# src/event_handler.py
def _action_new(self, detection: Detection, config: dict) -> bool:
    """
    Execute new action.

    Args:
        detection: Detection object
        config: Action configuration

    Returns:
        bool: True if action succeeded
    """
    # Implementation
    return True

# Register in __init__
self._action_handlers["new"] = self._action_new
```

## Questions?

If you have questions about contributing:

- Open a discussion on GitHub
- Check existing documentation
- Review closed issues for similar questions

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to MaixCAM Automation!
