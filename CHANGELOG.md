# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Initial project structure
- Camera management module
- Object detection module (YOLOv5 support)
- Display management with overlay rendering
- Event handler with trigger system
- Configuration management
- Support for custom MaixHub models
- GPIO integration for hardware control
- Multiple action types (notify, log, save, gpio)
- Statistics tracking for detection events

### Documentation
- Comprehensive README with setup instructions
- API reference documentation
- Configuration examples
- Custom model integration guide
- Extension guide for custom actions and detectors

## [1.0.0] - 2025-01-XX

### Initial Release

Features included:
- Real-time object detection on MaixCAM Pro
- Configurable camera settings (resolution, FPS)
- YOLOv5 model support with .mud format
- Event-driven automation triggers
- GPIO control for external hardware
- Display rendering with bounding boxes and labels
- Modular architecture for easy extension
- Comprehensive documentation

---

## Version History

### Version Numbering

This project follows [Semantic Versioning](https://semver.org/):
- **MAJOR** version for incompatible API changes
- **MINOR** version for new functionality in a backward compatible manner
- **PATCH** version for backward compatible bug fixes

### Categories

- **Added** for new features
- **Changed** for changes in existing functionality
- **Deprecated** for soon-to-be removed features
- **Removed** for now removed features
- **Fixed** for any bug fixes
- **Security** for vulnerability fixes

---

## Future Plans

### Planned Features

- [ ] Support for YOLOv8 models
- [ ] Multi-camera support
- [ ] Web interface for remote monitoring
- [ ] MQTT integration for IoT connectivity
- [ ] Advanced tracking algorithms
- [ ] Video recording capabilities
- [ ] Cloud storage integration
- [ ] Mobile app for configuration
- [ ] Performance optimizations
- [ ] Additional pre-trained models

### Under Consideration

- TensorFlow Lite model support
- Edge AI optimizations
- Multi-threaded processing
- Database integration for event logging
- RESTful API for external integrations

---

## Changelog Guidelines

When contributing, please update this changelog following these guidelines:

1. Add new entries under `[Unreleased]` section
2. Use the appropriate category (Added, Changed, Fixed, etc.)
3. Keep entries concise but descriptive
4. Reference issue/PR numbers when applicable
5. Follow the Keep a Changelog format

Example:
```markdown
### Added
- New face detection module (#123)
- Support for custom confidence thresholds per class (#124)

### Fixed
- Memory leak in camera manager (#125)
- GPIO pin configuration validation (#126)
```

---

[Unreleased]: https://github.com/yourusername/maixcam-automation/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/yourusername/maixcam-automation/releases/tag/v1.0.0
