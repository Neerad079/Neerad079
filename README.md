<div align="center">

<a href="https://neerad079.github.io/Portfolio/"><img src="./assets/hero.svg" width="100%" alt="Neerad S Ramesh, backend engineer. An exploded 3D view of a four-layer Spring architecture: controller, service, repository, database."/></a>

<p>
  <a href="https://neerad079.github.io/Portfolio/"><img src="./assets/link-portfolio.svg" height="36" alt="PORTFOLIO"/></a>&nbsp;<a href="https://hireiq.neerad.tech/"><img src="./assets/link-hireiq.svg" height="36" alt="HIREIQ"/></a>&nbsp;<a href="https://neerad079.github.io/Portfolio/Neerad_Resume_Full_Stack.pdf"><img src="./assets/link-resume.svg" height="36" alt="RESUME"/></a>&nbsp;<a href="mailto:neeradsramesh@gmail.com"><img src="./assets/link-email.svg" height="36" alt="EMAIL"/></a>
</p>

</div>

<img src="./assets/h-about.svg" width="100%" alt="GET /v1/about"/>

I build backend systems in **Java and Spring Boot**: REST APIs behind stateless **JWT / OAuth 2.0** security, a strict controller → service → repository split, and **JPA / Hibernate** over MySQL, with **Redis** where reads get hot. On the front end I use **React 19 + Vite**.

I'm a CS undergrad at **NIT Srinagar** (class of 2028), and I work on DSA one problem at a time.

<img src="./assets/about.svg" width="100%" alt="response.json: name Neerad S Ramesh; role Backend engineer, Java and Spring Boot; education B.Tech CSE, NIT Srinagar class of 2028; building secure REST APIs, full-stack apps, AI-powered tools; principles layered architecture, stateless auth, tests before trust; honors HackerRank Java 5-star, Razorpay AI BuildAthon 2026; status open to SWE internships."/>

<img src="./assets/h-projects.svg" width="100%" alt="GET /v1/projects"/>

<a href="https://hireiq.neerad.tech/"><img src="./assets/featured-hireiq.svg" width="100%" alt="HireIQ — AI job assistant built for Razorpay AI BuildAthon 2026. Pipeline: Resume and JD into Spring Boot API with JWT and OAuth2 into Nemotron prompt pipeline producing Fit Score, X-Y-Z Rewrites, and Interview Brief."/></a>

<sub>HireIQ: <a href="https://hireiq.neerad.tech/">live app</a> · <a href="https://github.com/Neerad079/AI-Resume-Analyzer">source</a></sub>

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/Neerad079/student-portal"><img src="./assets/iso-portal.svg" width="84" align="left" alt=""/></a>
      <h3><a href="https://github.com/Neerad079/student-portal">Student Login Portal</a></h3>
      <sub><b>SPRING SECURITY · JWT · RBAC</b></sub>
      <br clear="left"/>
      <p>Admin and student login on a strict four-layer architecture. A custom <code>JwtAuthFilter</code> runs before Spring's username/password filter, passwords are hashed with BCrypt, and the project went through 40+ commits on feature branches.</p>
      <code>Spring Boot</code> <code>Spring Security</code> <code>JWT</code> <code>Hibernate</code> <code>MySQL</code>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/Neerad079/google-form-clone-backend"><img src="./assets/iso-forms.svg" width="84" align="left" alt=""/></a>
      <h3><a href="https://github.com/Neerad079/google-form-clone-backend">Google Forms Clone</a></h3>
      <sub><b>HIBERNATE · RELATIONAL DESIGN</b></sub>
      <br clear="left"/>
      <p>A survey engine on a normalized four-entity schema (forms, questions, users, responses) that handles any question type without schema changes. The transactional DAO layer rolls back on failure, and response analytics use HQL aggregation instead of full scans.</p>
      <code>Java</code> <code>Hibernate ORM</code> <code>MySQL</code> <code>JDBC</code>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/Neerad079/Employee-Management-System"><img src="./assets/iso-ems.svg" width="84" align="left" alt=""/></a>
      <h3><a href="https://github.com/Neerad079/Employee-Management-System">Employee Management System</a></h3>
      <sub><b>SPRING BOOT 4 · REST + THYMELEAF</b></sub>
      <br clear="left"/>
      <p>One service with two front ends: a JSON API at <code>/api/employee</code> and a server-rendered Thymeleaf UI. It uses Jakarta validation plus business rules (unique codes, Indian mobile format, no future joining dates), and a <code>@RestControllerAdvice</code> maps errors to 400 / 404 / 409.</p>
      <code>Java 21</code> <code>Spring Boot 4</code> <code>JPA</code> <code>MySQL</code> <code>Thymeleaf</code>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/Neerad079/spring-boot-redis-cache"><img src="./assets/iso-cache.svg" width="84" align="left" alt=""/></a>
      <h3><a href="https://github.com/Neerad079/spring-boot-redis-cache">Spring Boot Redis Cache</a></h3>
      <sub><b>CACHING · CACHE-ASIDE</b></sub>
      <br clear="left"/>
      <p>A cache-aside reference: the first request for a city reads MySQL and writes Redis with a TTL, and every repeat request is served from Redis until the entry expires.</p>
      <code>Spring Boot</code> <code>Redis</code> <code>MySQL</code>
    </td>
  </tr>
</table>

<details>
<summary><b>More labs</b></summary>

| Repository | What it explores |
| :--- | :--- |
| [**springboot-docker-mysql**](https://github.com/Neerad079/springboot-docker-mysql) | Spring Boot 4 / Java 21 + MySQL 8.4 fully containerized with Docker Compose. |
| [**Inspect-iq**](https://github.com/Neerad079/Inspect-iq) | SmartInspect AI backend: JWT login, admin / inspector roles, Dockerized. |
| [**GithubActions**](https://github.com/Neerad079/GithubActions) | CI pipeline: Maven build, tests and Docker packaging on every push. |
| [**Spring-Security**](https://github.com/Neerad079/Spring-Security) | Spring Security filter chain and auth experiments. |
| [**OAuth2**](https://github.com/Neerad079/OAuth2) | OAuth 2.0 social login with Spring. |
| [**neetcode-submissions**](https://github.com/Neerad079/neetcode-submissions) | Java solutions to the NeetCode problem set. |

</details>

<img src="./assets/h-stack.svg" width="100%" alt="GET /v1/stack"/>

<img src="./assets/stack.svg" width="100%" alt="Maven dependency tree: java 21, spring-boot, spring-security, jwt, oauth2, spring-data-jpa, hibernate, mysql 8, redis, react 19, vite, thymeleaf, junit 5, mockito, docker, github-actions, maven, git."/>

<img src="./assets/h-activity.svg" width="100%" alt="GET /v1/activity"/>

<img src="./assets/activity.svg" width="100%" alt="3D isometric skyline of GitHub contributions over the last 12 months"/>

<sub>Rendered from my real contribution calendar and rebuilt daily by a GitHub Action.</sub>

<img src="./assets/h-contact.svg" width="100%" alt="POST /v1/contact"/>

<div align="center">

**Hiring for a backend or full-stack internship, or building something on the JVM? My inbox is open.**

<p>
  <a href="https://neerad079.github.io/Portfolio/"><img src="./assets/link-portfolio.svg" height="36" alt="PORTFOLIO"/></a>&nbsp;<a href="https://hireiq.neerad.tech/"><img src="./assets/link-hireiq.svg" height="36" alt="HIREIQ"/></a>&nbsp;<a href="https://neerad079.github.io/Portfolio/Neerad_Resume_Full_Stack.pdf"><img src="./assets/link-resume.svg" height="36" alt="RESUME"/></a>&nbsp;<a href="mailto:neeradsramesh@gmail.com"><img src="./assets/link-email.svg" height="36" alt="EMAIL"/></a>
</p>

<img src="./assets/footer.svg" width="100%" alt="HTTP/1.1 200 OK · Connection: close · © 2026 Neerad S Ramesh"/>

</div>
