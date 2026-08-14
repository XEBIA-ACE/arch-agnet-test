# AGENTS.md — Employee HR Management Service

## 1. Stack

| Technology | Role |
|---|---|
| **.NET Core 8 (ASP.NET Core Web API)** | Primary API host; REST endpoints for profiles, leave, analytics |
| **Spring Boot 3.x (Java 21)** | Secondary service host for event-driven workflows and bulk processing |
| **Entity Framework Core 8** | ORM for .NET Core data access layer |
| **Hibernate 6 (via Spring Data JPA)** | ORM for Spring Boot data access layer |
| **PostgreSQL 16** | Primary relational database (preferred); MS SQL Server 2022 as alternate |
| **Apache Kafka 3.x** | Event streaming for onboarding, leave approvals, profile updates |
| **RabbitMQ 3.x** | Fallback/alternative message broker for workflow notifications |
| **MassTransit 8** | .NET abstraction layer over Kafka/RabbitMQ |
| **Spring Kafka / Spring AMQP** | Spring Boot abstraction over Kafka/RabbitMQ |
| **FluentValidation** | Request validation in .NET Core layer |
| **AutoMapper** | DTO ↔ domain mapping in .NET Core |
| **MapStruct** | DTO ↔ domain mapping in Spring Boot |
| **Serilog** | Structured logging in .NET Core |
| **Logback + SLF4J** | Structured logging in Spring Boot |
| **Polly** | Resilience and retry policies in .NET Core |
| **Resilience4j** | Resilience and retry policies in Spring Boot |
| **xUnit + Moq + FluentAssertions** | Unit and integration testing in .NET Core |
| **JUnit 5 + Mockito + AssertJ** | Unit and integration testing in Spring Boot |
| **Testcontainers** | Ephemeral PostgreSQL/Kafka containers for integration tests (both stacks) |
| **Swagger / OpenAPI 3** | API documentation (both stacks) |
| **Keycloak (OIDC/JWT)** | Organisation-wide authentication integration |
| **Docker + Docker Compose** | Containerisation and local orchestration |
| **GitHub Actions** | CI/CD pipeline |
| **Liquibase** | Database schema migrations (both stacks share one migration set) |

---

## 2. Project Structure

```
employee-hr-management/
│
├── AGENTS.md                          # This file
├── tasks.md                           # Agent-generated task tracker (created before coding)
├── README.md                          # Human-readable overview
├── docker-compose.yml                 # Full local stack orchestration
├── docker-compose.override.yml        # Developer overrides (ports, volumes)
├── .env.example                       # Environment variable template
├── .gitignore
│
├── docs/
│   └── adr/                           # Architecture Decision Records
│
├── migrations/                        # Shared Liquibase changesets (single source of truth)
│   ├── liquibase.properties
│   └── changelog/
│       ├── db.changelog-master.xml
│       ├── v1.0/
│       │   ├── 001_create_employees.xml
│       │   ├── 002_create_leave_types.xml
│       │   ├── 003_create_leave_entitlements.xml
│       │   ├── 004_create_leave_requests.xml
│       │   └── 005_create_audit_log.xml
│       └── v1.1/
│           └── ...
│
├── src/
│   │
│   ├── HrManagement.Api/              # .NET Core ASP.NET Core Web API project
│   │   ├── HrManagement.Api.csproj
│   │   ├── Program.cs                 # App bootstrap, DI registration, middleware pipeline
│   │   ├── appsettings.json
│   │   ├── appsettings.Development.json
│   │   ├── appsettings.Production.json
│   │   │
│   │   ├── Controllers/
│   │   │   ├── EmployeesController.cs         # CRUD for employee profiles
│   │   │   ├── LeaveTypesController.cs        # Leave type management
│   │   │   ├── LeaveEntitlementsController.cs # Entitlement management per employee
│   │   │   ├── LeaveRequestsController.cs     # Submit, approve, reject leave
│   │   │   ├── BulkController.cs              # Bulk import/export endpoints
│   │   │   └── ReportsController.cs           # Analytics and reporting
│   │   │
│   │   ├── Middleware/
│   │   │   ├── ExceptionHandlingMiddleware.cs  # Global error handler → ProblemDetails
│   │   │   ├── AuditMiddleware.cs             # Emit audit events on mutating requests
│   │   │   └── CorrelationIdMiddleware.cs     # Propagate X-Correlation-ID header
│   │   │
│   │   └── Extensions/
│   │       ├── ServiceCollectionExtensions.cs # DI wiring helpers
│   │       └── SwaggerExtensions.cs           # OpenAPI config
│   │
│   ├── HrManagement.Application/     # .NET Core Application layer (use-cases)
│   │   ├── HrManagement.Application.csproj
│   │   │
│   │   ├── Employees/
│   │   │   ├── Commands/
│   │   │   │   ├── CreateEmployeeCommand.cs
│   │   │   │   ├── CreateEmployeeCommandHandler.cs
│   │   │   │   ├── UpdateEmployeeCommand.cs
│   │   │   │   ├── UpdateEmployeeCommandHandler.cs
│   │   │   │   ├── TerminateEmployeeCommand.cs
│   │   │   │   └── TerminateEmployeeCommandHandler.cs
│   │   │   ├── Queries/
│   │   │   │   ├── GetEmployeeByIdQuery.cs
│   │   │   │   ├── GetEmployeeByIdQueryHandler.cs
│   │   │   │   ├── ListEmployeesQuery.cs
│   │   │   │   └── ListEmployeesQueryHandler.cs
│   │   │   ├── Validators/
│   │   │   │   ├── CreateEmployeeCommandValidator.cs
│   │   │   │   └── UpdateEmployeeCommandValidator.cs
│   │   │   └── Dtos/
│   │   │       ├── EmployeeDto.cs
│   │   │       ├── CreateEmployeeRequest.cs
│   │   │       └── UpdateEmployeeRequest.cs
│   │   │
│   │   ├── Leave/
│   │   │   ├── Commands/
│   │   │   │   ├── SubmitLeaveRequestCommand.cs
│   │   │   │   ├── SubmitLeaveRequestCommandHandler.cs
│   │   │   │   ├── ApproveLeaveRequestCommand.cs
│   │   │   │   ├── ApproveLeaveRequestCommandHandler.cs
│   │   │   │   ├── RejectLeaveRequestCommand.cs
│   │   │   │   └── RejectLeaveRequestCommandHandler.cs
│   │   │   ├── Queries/
│   │   │   │   ├── GetLeaveBalanceQuery.cs
│   │   │   │   ├── GetLeaveBalanceQueryHandler.cs
│   │   │   │   ├── ListLeaveRequestsQuery.cs
│   │   │   │   └── ListLeaveRequestsQueryHandler.cs
│   │   │   ├── Validators/
│   │   │   │   └── SubmitLeaveRequestCommandValidator.cs
│   │   │   ├── Services/
│   │   │   │   └── LeaveCalculationService.cs  # Business logic: balance calc, policy checks
│   │   │   └── Dtos/
│   │   │       ├── LeaveRequestDto.cs
│   │   │       ├── LeaveBalanceDto.cs
│   │   │       └── SubmitLeaveRequest.cs
│   │   │
│   │   ├── Bulk/
│   │   │   ├── ImportEmployeesCommand.cs
│   │   │   ├── ImportEmployeesCommandHandler.cs
│   │   │   ├── ExportEmployeesQuery.cs
│   │   │   └── ExportEmployeesQueryHandler.cs
│   │   │
│   │   ├── Common/
│   │   │   ├── Interfaces/
│   │   │   │   ├── IEmployeeRepository.cs
│   │   │   │   ├── ILeaveRepository.cs
│   │   │   │   ├── ILeaveTypeRepository.cs
│   │   │   │   ├── IUnitOfWork.cs
│   │   │   │   ├── IEventPublisher.cs
│   │   │   │   └── IAuditService.cs
│   │   │   ├── Behaviours/
│   │   │   │   ├── ValidationBehaviour.cs     # MediatR pipeline: validate before handle
│   │   │   │   ├── LoggingBehaviour.cs        # MediatR pipeline: structured logging
│   │   │   │   └── TransactionBehaviour.cs    # MediatR pipeline: wrap in DB transaction
│   │   │   ├── Mappings/
│   │   │   │   └── MappingProfile.cs          # AutoMapper profile (all mappings here)
│   │   │   └── Exceptions/
│   │   │       ├── NotFoundException.cs
│   │   │       ├── ValidationException.cs
│   │   │       ├── ConflictException.cs
│   │   │       └── ForbiddenException.cs
│   │   │
│   │   └── Events/
│   │       ├── EmployeeCreatedEvent.cs
│   │       ├── EmployeeTerminatedEvent.cs
│   │       ├── LeaveRequestSubmittedEvent.cs
│   │       ├── LeaveRequestApprovedEvent.cs
│   │       └── LeaveRequestRejectedEvent.cs
│   │
│   ├── HrManagement.Domain/           # .NET Core Domain layer (pure business entities)
│   │   ├── HrManagement.Domain.csproj
│   │   │
│   │   ├── Entities/
│   │   │   ├── Employee.cs            # Aggregate root
│   │   │   ├── EmploymentHistory.cs
│   │   │   ├── ContactInfo.cs
│   │   │   ├── LeaveType.cs
│   │   │   ├── LeaveEntitlement.cs
│   │   │   ├── LeaveRequest.cs
│   │   │   └── LeaveBalance.cs
│   │   │
│   │   ├── Enums/
│   │   │   ├── EmployeeStatus.cs      # Active, Terminated, OnLeave, Suspended
│   │   │   ├── LeaveTypeCategory.cs   # Annual, Sick, Maternity, Paternity, Custom
│   │   │   └── LeaveRequestStatus.cs  # Pending, Approved, Rejected, Cancelled
│   │   │
│   │   └── ValueObjects/
│   │       ├── EmployeeId.cs
│   │       ├── EmailAddress.cs
│   │       ├── PhoneNumber.cs
│   │       └── DateRange.cs
│   │
│   ├── HrManagement.Infrastructure/  # .NET Core Infrastructure layer
│   │   ├── HrManagement.Infrastructure.csproj
│   │   │
│   │   ├── Persistence/
│   │   │   ├── HrDbContext.cs                  # EF Core DbContext
│   │   │   ├── Configurations/
│   │   │   │   ├── EmployeeConfiguration.cs    # IEntityTypeConfiguration<Employee>
│   │   │   │   ├── LeaveTypeConfiguration.cs
│   │   │   │   ├── LeaveRequestConfiguration.cs
│   │   │   │   └── LeaveEntitlementConfiguration.cs
│   │   │   ├── Repositories/
│   │   │   │   ├── EmployeeRepository.cs
│   │   │   │   ├── LeaveRepository.cs
│   │   │   │   └── LeaveTypeRepository.cs
│   │   │   └── UnitOfWork.cs
│   │   │
│   │   ├── Messaging/
│   │   │   ├── KafkaEventPublisher.cs          # MassTransit Kafka producer
│   │   │   ├── RabbitMqEventPublisher.cs       # MassTransit RabbitMQ producer
│   │   │   ├── Consumers/
│   │   │   │   ├── OnboardingEventConsumer.cs
│   │   │   │   └── LeaveApprovalEventConsumer.cs
│   │   │   └── EventPublisherFactory.cs        # Selects Kafka or RabbitMQ at runtime
│   │   │
│   │   ├── Auth/
│   │   │   └── KeycloakAuthenticationExtensions.cs  # JWT bearer + OIDC config
│   │   │
│   │   ├── Audit/
│   │   │   └── AuditService.cs                # Writes to audit_log table + emits event
│   │   │
│   │   └── Bulk/
│   │       ├── CsvEmployeeImporter.cs
│   │       └── CsvEmployeeExporter.cs
│   │
│   └── hr-workflow-service/           # Spring Boot service (Java 21)
│       ├── pom.xml                    # Maven build descriptor
│       ├── Dockerfile
│       │
│       └── src/
│           ├── main/
│           │   ├── java/com/hrmanagement/workflow/
│           │   │   ├── HrWorkflowServiceApplication.java   # @SpringBootApplication entry
│           │   │   │
│           │   │   ├── config/
│           │   │   │   ├── KafkaConfig.java
│           │   │   │   ├── RabbitMqConfig.java
│           │   │   │   ├── SecurityConfig.java             # Keycloak JWT resource server
│           │   │   │   ├── JpaConfig.java
│           │   │   │   └── OpenApiConfig.java
│           │   │   │
│           │   │   ├── domain/
│           │   │   │   ├── entity/
│           │   │   │   │   ├── Employee.java
│           │   │   │   │   ├── LeaveRequest.java
│           │   │   │   │   └── WorkflowTask.java
│           │   │   │   ├── enums/
│           │   │   │   │   ├── EmployeeStatus.java
│           │   │   │   │   └── LeaveRequestStatus.java
│           │   │   │   └── valueobject/
│           │   │   │       └── DateRange.java
│           │   │   │
│           │   │   ├── repository/
│           │   │   │   ├── EmployeeRepository.java         # JpaRepository extension
│           │   │   │   ├── LeaveRequestRepository.java
│           │   │   │   └── WorkflowTaskRepository.java
│           │   │   │
│           │   │   ├── service/
│           │   │   │   ├── OnboardingWorkflowService.java
│           │   │   │   ├── LeaveApprovalWorkflowService.java
│           │   │   │   ├──