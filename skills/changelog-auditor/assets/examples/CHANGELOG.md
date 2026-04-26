# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- New PDF export feature for reports
- Keyboard shortcuts for common actions

### Changed
- Improved dashboard loading performance

## [2.1.0] - 2024-01-15

### Added
- **Dark Mode**: System-wide dark mode support with automatic theme detection
- **Batch Export**: Export multiple reports simultaneously in various formats
- **API Rate Limiting**: Configurable rate limiting for API endpoints

### Changed
- **Performance**: Reduced dashboard initial load time by 40%
- **Dependencies**: Upgraded React to 18.2.0 and TypeScript to 5.3.0

### Deprecated
- **Legacy API**: The `/api/v1/reports` endpoint is deprecated. Use `/api/v2/reports` instead. Will be removed in v3.0.0.

### Fixed
- **Memory Leak**: Fixed memory leak in WebSocket connection handler
- **Timezone**: Corrected timezone handling in scheduled task execution
- **Mobile Layout**: Resolved layout issues on screens smaller than 375px

### Security
- **XSS**: Fixed cross-site scripting vulnerability in user comment rendering
- **Dependencies**: Updated `lodash` to 4.17.21 to address CVE-2021-23337

## [2.0.0] - 2024-01-01

### Added
- **Plugin System**: Extensible plugin architecture for custom integrations
- **Multi-tenancy**: Support for multiple organizations with isolated data

### Changed
- **API v2**: Complete API redesign with better error handling and pagination
- **Database Schema**: Optimized database schema for better query performance

### Removed
- **IE11 Support**: Dropped support for Internet Explorer 11
- **API v1**: Removed deprecated v1 API endpoints

### Fixed
- **Authentication**: Fixed token refresh issue causing unexpected logouts
- **File Upload**: Resolved file upload failures for files larger than 10MB

### Security
- **Authentication**: Implemented secure session management with rotating tokens

## [1.5.0] - 2023-12-15

### Added
- **Notifications**: Real-time notification system with email digest
- **Audit Log**: Comprehensive audit logging for compliance requirements

### Changed
- **UI Refresh**: Updated color scheme and typography for better accessibility

### Fixed
- **Search**: Fixed search not returning results for special characters
- **Export**: Resolved CSV export encoding issues for non-ASCII characters

## [1.4.0] - 2023-12-01

### Added
- **Team Collaboration**: Real-time collaborative editing for documents
- **Version History**: Document version history with restore capability

### Fixed
- **Sync**: Fixed data synchronization issues in offline mode

## [1.3.0] - 2023-11-15

### Added
- **Custom Fields**: User-defined custom fields for records
- **Webhooks**: Outgoing webhooks for integration with external services

### Changed
- **Dashboard**: Redesigned dashboard with customizable widgets

### Fixed
- **Performance**: Resolved slow loading for large datasets

## [1.2.0] - 2023-11-01

### Added
- **Reports**: Custom report builder with scheduling capability
- **SSO**: Single sign-on integration with SAML 2.0 providers

### Fixed
- **Permissions**: Fixed permission inheritance for nested folders

## [1.1.0] - 2023-10-15

### Added
- **Search**: Full-text search with filters and saved searches
- **Tags**: Tagging system for organizing records

### Fixed
- **Import**: Fixed CSV import for files with BOM marker

## [1.0.0] - 2023-10-01

### Added
- Initial release with core features:
  - User authentication and authorization system
  - Document management with version control
  - Basic reporting and analytics dashboard
  - RESTful API for third-party integrations
