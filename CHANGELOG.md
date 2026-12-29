# [0.20.0](https://github.com/tagbase/tagbase-server/compare/v0.19.1...v0.20.0) (2026-12-29)


### Features

* cancel queued and running ingest jobs ([#517](https://github.com/tagbase/tagbase-server/issues/517)) ([9c11325](https://github.com/tagbase/tagbase-server/commit/9c11325b8e711ca97cf99b98d241cd04b8c95aa6)), closes [#507](https://github.com/tagbase/tagbase-server/issues/507)

## [0.19.1](https://github.com/tagbase/tagbase-server/compare/v0.19.0...v0.19.1) (2026-12-04)


### Bug Fixes

* keep tag_id advancing across compose restarts ([#502](https://github.com/tagbase/tagbase-server/issues/502)) ([21f6618](https://github.com/tagbase/tagbase-server/commit/21f66188ac5c27dba0b36735597050d2b0e37b9d))

# [0.19.0](https://github.com/tagbase/tagbase-server/compare/v0.18.0...v0.19.0) (2026-11-24)


### Bug Fixes

* **deps:** align OpenTelemetry pins and keep them in one Renovate group ([#499](https://github.com/tagbase/tagbase-server/issues/499)) ([1f916c3](https://github.com/tagbase/tagbase-server/commit/1f916c3e8a7306f96b7e7e34a70565bc19be241c))
* keep upload.js in the release API-prefix rewrite ([#498](https://github.com/tagbase/tagbase-server/issues/498)) ([de7dcf6](https://github.com/tagbase/tagbase-server/commit/de7dcf6c64a4630be82e760eb81c227e74f404f7))


### Features

* **ingest:** show per-job progress and logs on the upload page ([#497](https://github.com/tagbase/tagbase-server/issues/497)) ([41623c8](https://github.com/tagbase/tagbase-server/commit/41623c86e2f48df443702edbb23a52b4fa6d9f2b))
* simplify getting lat/long while ingesting ([9c5a734](https://github.com/tagbase/tagbase-server/commit/9c5a734fa0611fe175b9104236269ac6a324b168))


### Performance Improvements

* **ingest:** sort time-series inserts and tune Postgres ([#483](https://github.com/tagbase/tagbase-server/issues/483)) ([6987923](https://github.com/tagbase/tagbase-server/commit/69879231a36adab361d157de2aeafd07779d4841))

# [0.18.0](https://github.com/tagbase/tagbase-server/compare/v0.17.0...v0.18.0) (2026-10-22)


### Bug Fixes

* db-migrate publish entrypoint ([#473](https://github.com/tagbase/tagbase-server/issues/473)) ([193ef94](https://github.com/tagbase/tagbase-server/commit/193ef945d31e48f5af2613f45866f787f1dc8d7a))
* rebuild the time-series date index after large eTUFF loads ([#461](https://github.com/tagbase/tagbase-server/issues/461)) ([06341f8](https://github.com/tagbase/tagbase-server/commit/06341f8d648d9b6fc0a3630aadf8c8e0095ae75a))
* specify db-migrate-platform to avoid platform mismatches ([#472](https://github.com/tagbase/tagbase-server/issues/472)) ([5b1e9f7](https://github.com/tagbase/tagbase-server/commit/5b1e9f7d9afe5aabd34cf36572660010eab1baba))


### Features

* **ingest:** accept uploads and queue them as jobs ([#437](https://github.com/tagbase/tagbase-server/issues/437)) ([f93fc8d](https://github.com/tagbase/tagbase-server/commit/f93fc8dfc6089abd34e71333b9450d1370b71840))
* preload the pgAdmin PostGIS server ([#444](https://github.com/tagbase/tagbase-server/issues/444)) ([be049e1](https://github.com/tagbase/tagbase-server/commit/be049e1bfeef5bbc9b8a6d3927f6f26f2b1e57d9))

# [0.17.0](https://github.com/tagbase/tagbase-server/compare/v0.16.2...v0.17.0) (2026-10-12)


### Bug Fixes

* return trace-id as part of ingest response to improve traceability ([d561ec6](https://github.com/tagbase/tagbase-server/commit/d561ec6842f6b5feaaa255348fd5ddd29a38fbf8))


### Features

* add sequence object db migration step ([05ddef4](https://github.com/tagbase/tagbase-server/commit/05ddef4657393f5160c57f6f7d73394816bb8b1b))
* increase time outs for nginx.conf, nginx.test.conf, gunicorn.conf.py ([c47b5ac](https://github.com/tagbase/tagbase-server/commit/c47b5acbdbccc72148ea07cc681143f095fdebbd))

## [0.16.2](https://github.com/tagbase/tagbase-server/compare/v0.16.1...v0.16.2) (2026-09-23)


### Bug Fixes

* keep Alloy running on reused data volumes ([#435](https://github.com/tagbase/tagbase-server/issues/435)) ([33234d2](https://github.com/tagbase/tagbase-server/commit/33234d2d746ea9ed9521aeb61fc05543c172b724))

## [0.16.1](https://github.com/tagbase/tagbase-server/compare/v0.16.0...v0.16.1) (2026-09-23)

# [0.16.0](https://github.com/tagbase/tagbase-server/compare/v0.15.0...v0.16.0) (2026-09-13)


### Features

* publish Compose OCI stack with runtime TLS ([#427](https://github.com/tagbase/tagbase-server/issues/427)) ([0ed74a1](https://github.com/tagbase/tagbase-server/commit/0ed74a1a1c6911f5355e5ef2cd70848b32d75dcb))

# [0.15.0](https://github.com/tagbase/tagbase-server/compare/v0.14.0...v0.15.0) (2026-09-06)


### Bug Fixes

* clear SonarCloud security C and code smells ([#364](https://github.com/tagbase/tagbase-server/issues/364)) ([a94b063](https://github.com/tagbase/tagbase-server/commit/a94b063c37c31a93314ff53650f90b83b9db3d3c))
* remove last Sonar commented-code smell ([#365](https://github.com/tagbase/tagbase-server/issues/365)) ([a773ea2](https://github.com/tagbase/tagbase-server/commit/a773ea23fa94c0f5973c984d5cbcb76009658e0e))
* restore ingest schema init and metadata seeding ([#378](https://github.com/tagbase/tagbase-server/issues/378)) ([645915d](https://github.com/tagbase/tagbase-server/commit/645915d563b215ab57026bcbe04c99b94c1d212f))
* stop Grafana re-auth and fswatch single-file drops ([#379](https://github.com/tagbase/tagbase-server/issues/379)) ([3f71eeb](https://github.com/tagbase/tagbase-server/commit/3f71eebc5b05252ce332c67c7a392963e0709173))


### Features

* add OpenTelemetry ingest telemetry with Alloy LGTM stack ([#367](https://github.com/tagbase/tagbase-server/issues/367)) ([cec3d38](https://github.com/tagbase/tagbase-server/commit/cec3d38f6ab45560d4b03f2ffacee4d0af50ef46))

# Changelog

This file is generated by the release workflow ([semantic-release](https://github.com/semantic-release/semantic-release)).
Do not edit it by hand.

The **Unreleased** heading is rewritten on each release. History below was seeded from GitHub Releases.

## [Unreleased]

## [v0.14.0] - 2023-08-23

## What's Changed
* chore(deps): update dependency flask-cors to v4 by @renovate in https://github.com/tagbase/tagbase-server/pull/275
* chore(deps): update dependency pytest to ~=7.4.0 by @renovate in https://github.com/tagbase/tagbase-server/pull/273
* chore(deps): update dependency mock to v5.1.0 by @renovate in https://github.com/tagbase/tagbase-server/pull/278
* chore(deps): update dependency pytest-randomly to v3.13.0 by @renovate in https://github.com/tagbase/tagbase-server/pull/277
* chore(deps): update dependency gunicorn to v21 by @renovate in https://github.com/tagbase/tagbase-server/pull/279
* chore(deps): update dependency gunicorn to v21.2.0 by @renovate in https://github.com/tagbase/tagbase-server/pull/280
* chore(deps): update dependency psycopg2-binary to v2.9.7 by @renovate in https://github.com/tagbase/tagbase-server/pull/281
* chore(deps): update dependency pytest-randomly to v3.15.0 by @renovate in https://github.com/tagbase/tagbase-server/pull/282
* ISSUE-272 Support upserts and deletes on metadata only by @renato2099 in https://github.com/tagbase/tagbase-server/pull/274
* ISSUE-276 Concurrent file uploads result in incorrect dataset_id reservations by @lewismc in https://github.com/tagbase/tagbase-server/pull/286


**Full Changelog**: https://github.com/tagbase/tagbase-server/compare/v0.13.0...v0.14.0

## [v0.13.0] - 2023-06-12

## What's Changed
* chore(deps): update dependency requests to ~=2.31.0 by @renovate in https://github.com/tagbase/tagbase-server/pull/268
* ISSUE-238 Scenarios for the acquisition of data files and file versioning by @lewismc in https://github.com/tagbase/tagbase-server/pull/265


**Full Changelog**: https://github.com/tagbase/tagbase-server/compare/v0.12.0...v0.13.0

## [v0.12.0] - 2023-05-18

## What's Changed
* 235: Replace delete statements for stored-procedures by @renato2099 in https://github.com/tagbase/tagbase-server/pull/261
* Revert "240: Fix issue 240 avoid loading entire observation file" by @lewismc in https://github.com/tagbase/tagbase-server/pull/263
* ISSUE-239 Implement signature calculation for each file by @lewismc in https://github.com/tagbase/tagbase-server/pull/264


**Full Changelog**: https://github.com/tagbase/tagbase-server/compare/v0.11.0...v0.12.0

## [v0.11.0] - 2023-05-10

## What's Changed
* Configure Renovate by @renovate in https://github.com/tagbase/tagbase-server/pull/226
* Update pytest requirement from ~=7.3.0 to ~=7.3.1 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/230
* Update dependency mock to v5.0.2 by @renovate in https://github.com/tagbase/tagbase-server/pull/233
* ISSUE-180 Implement DELETE admin tasks for tags and submissions by @lewismc in https://github.com/tagbase/tagbase-server/pull/228
* Update dependency flask to v2.2.5 [SECURITY] by @renovate in https://github.com/tagbase/tagbase-server/pull/253
* ISSUE-254 ErrorContainer schema minItems needs to be greater than 0 in openapi.yaml by @lewismc in https://github.com/tagbase/tagbase-server/pull/259
* Update dependency requests to ~=2.30.0 by @renovate in https://github.com/tagbase/tagbase-server/pull/256
* 240: Fix issue 240 avoid loading entire observation file by @renato2099 in https://github.com/tagbase/tagbase-server/pull/241
* ISSUE-255 Remove dependabot.yml as Github Action by @lewismc in https://github.com/tagbase/tagbase-server/pull/260

## New Contributors
* @renovate made their first contribution in https://github.com/tagbase/tagbase-server/pull/226

**Full Changelog**: https://github.com/tagbase/tagbase-server/compare/v0.10.1...v0.11.0

## [v0.10.1] - 2023-04-13

## What's Changed
* ISSUE-221 Upgrade to kartoza/pg-backup:15-3.3 by @lewismc in https://github.com/tagbase/tagbase-server/pull/222
* ISSUE-220 data_position.lon needs to be cast to double in tagbase_materialized_views.sql by @lewismc in https://github.com/tagbase/tagbase-server/pull/223
* ISSUE-224 metadata.tag_id incorrectly mimics metadata.submission_id by @lewismc in https://github.com/tagbase/tagbase-server/pull/225


**Full Changelog**: https://github.com/tagbase/tagbase-server/compare/v0.10.0...v0.10.1

## [v0.10.0] - 2023-04-11

## What's Changed
* Bump psycopg2-binary from 2.9.5 to 2.9.6 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/210
* ISSUE-211 fswatch needs to account for empty files created by sftp clients by @lewismc in https://github.com/tagbase/tagbase-server/pull/214
* ISSUE-205 Is TestIngest PG_VERSION Class Variable required? by @lewismc in https://github.com/tagbase/tagbase-server/pull/212
* Fixes #215 by @renato2099 in https://github.com/tagbase/tagbase-server/pull/216
* Update pytest requirement from ~=7.2.2 to ~=7.3.0 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/217
* ISSUE-218 data_position.lon needs to be cast to integer in tagbase_materialized_views.sql by @lewismc in https://github.com/tagbase/tagbase-server/pull/219


**Full Changelog**: https://github.com/tagbase/tagbase-server/compare/v0.9.0...v0.10.0

## [v0.9.0] - 2023-03-29

## What's Changed
* Update pytest requirement from ~=7.2.1 to ~=7.2.2 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/197
* Refactoring for reducing number of queries by @renato2099 in https://github.com/tagbase/tagbase-server/pull/188
* 194: Specify fswatch events by @renato2099 in https://github.com/tagbase/tagbase-server/pull/198
* ISSUE-200 Address duplicate tagbase_server dependecy declarations by @lewismc in https://github.com/tagbase/tagbase-server/pull/201
* ISSUE-202 Use dynamic metadata in pyproject.toml to deduplicate dependency definitions by @lewismc in https://github.com/tagbase/tagbase-server/pull/203
* ISSUE-195 Prevent tagbase_schema.sql from being bootstapped on every PostGIS container startup by @lewismc in https://github.com/tagbase/tagbase-server/pull/206
* Compute submission_id, tag_id sequences  by @renato2099 in https://github.com/tagbase/tagbase-server/pull/204
* Revert "Compute submission_id, tag_id sequences " by @lewismc in https://github.com/tagbase/tagbase-server/pull/207
* Minor suggested fix for fswatch events subset by @lewismc in https://github.com/tagbase/tagbase-server/pull/209


**Full Changelog**: https://github.com/tagbase/tagbase-server/compare/v0.8.0...v0.9.0

## [v0.8.0] - 2023-02-23

## What's Changed
* ISSUE-118 Replace submission.version with submission.solution_id and ensure solution_id is populated through data_position and metadata_position by @lewismc in https://github.com/tagbase/tagbase-server/pull/119
* Bump connexion[swagger-ui] from 2.13.1 to 2.14.0 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/117
* ISSUE-104 Implement python-slack-sdk for realtime notifications by @lewismc in https://github.com/tagbase/tagbase-server/pull/120
* ISSUE-124 Ensure that metadata is returned with GET /tags/{tag_id} by @lewismc in https://github.com/tagbase/tagbase-server/pull/125
* ISSUE-128 Augment tagbase_server docker composition to add a volume claim for log duplication by @lewismc in https://github.com/tagbase/tagbase-server/pull/129
* Supersede https://github.com/tagbase/tagbase-server/pull/109 by @lewismc in https://github.com/tagbase/tagbase-server/pull/130
* Revert "Supersede https://github.com/tagbase/tagbase-server/pull/109" by @lewismc in https://github.com/tagbase/tagbase-server/pull/131
* Upgrade gh action by @lewismc in https://github.com/tagbase/tagbase-server/pull/132
* ISSUE-126 Minor schema updates for new data_positions flag_as_reference field and updated Submissions table Filename field by @lewismc in https://github.com/tagbase/tagbase-server/pull/127
* Bump flask[async] from 2.1.2 to 2.1.3 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/134
* ISSUE-135 Implement auto-update mechanism for eTagMetadataInventory.csv and eTUFF-ObservationTypes.csv by @lewismc in https://github.com/tagbase/tagbase-server/pull/154
* ISSUE-137 Revert submissions.solution_id to submission.version by @lewismc in https://github.com/tagbase/tagbase-server/pull/158
* ISSUE-56 Implement reverse proxy in docker composition by @lewismc in https://github.com/tagbase/tagbase-server/pull/159
* ISSUE-66 Implement POST logic for /ingest path by @lewismc in https://github.com/tagbase/tagbase-server/pull/161
* ISSUE-156 Add service to notify Slack of Docker events by @lewismc in https://github.com/tagbase/tagbase-server/pull/169
* Update pytest requirement from ~=7.1.2 to ~=7.2.0 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/151
* ISSUE-162 Data in iccat_gbyp0008_eTUFF.txt violates NON-NULL table constraint by @lewismc in https://github.com/tagbase/tagbase-server/pull/171
* ISSUE-163 Data in iccat_gbyp0001_ArgosTrans_eTUFF.txt violates foreign key constraint histogrambindata_histogrambininfo_fkey by @lewismc in https://github.com/tagbase/tagbase-server/pull/172
* ISSUE-176 Upgrade to pgAdmin4:latest by @lewismc in https://github.com/tagbase/tagbase-server/pull/177
* ISSUE-166 PostGIS support by @lewismc in https://github.com/tagbase/tagbase-server/pull/178
* Update pytest requirement from ~=7.2.0 to ~=7.2.1 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/182
* ISSUE-183 Augment unit testing, tox and CI to cover Python 3.11 by @lewismc in https://github.com/tagbase/tagbase-server/pull/184
* Tiny bugs by @renato2099 in https://github.com/tagbase/tagbase-server/pull/187
* Bump connexion[swagger-ui] from 2.14.1 to 2.14.2 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/186
* Bump werkzeug from 2.2.2 to 2.2.3 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/192
* Bump flask[async] from 2.2.2 to 2.2.3 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/193
* ISSUE-189 Implement a filesystem watch to enable automated ingestion by @lewismc in https://github.com/tagbase/tagbase-server/pull/190

## New Contributors
* @renato2099 made their first contribution in https://github.com/tagbase/tagbase-server/pull/187

**Full Changelog**: https://github.com/tagbase/tagbase-server/compare/v0.7.0...v0.8.0

## [v0.7.0] - 2022-06-19

## What's Changed
* ISSUE-99 Implement new schema updates to tagbase-schema.sql to accomodate multiple position dataset solutions per tag deployment by @lewismc in https://github.com/tagbase/tagbase-server/pull/107
* ISSUE-111 Refactor unpacking and processing of compressed binary formats by @lewismc in https://github.com/tagbase/tagbase-server/pull/112
* Bump actions/checkout from 2 to 3 by @dependabot in https://github.com/tagbase/tagbase-server/pull/110
* ISSUE-113 Run parallel ingestion tasks when compressed binary archive is provided by @lewismc in https://github.com/tagbase/tagbase-server/pull/114
* ISSUE-115 Simplify data_migration TRIGGER logic by @lewismc in https://github.com/tagbase/tagbase-server/pull/116


**Full Changelog**: https://github.com/tagbase/tagbase-server/compare/v0.6.0...v0.7.0

## [v0.6.0] - 2022-06-10

## What's Changed
* ISSUE-87 Python backend implementation for /tags API by @lewismc in https://github.com/tagbase/tagbase-server/pull/92
* Bump werkzeug from 2.1.0 to 2.1.1 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/93
* ISSUE-71 Add Python Test Coverage to Sonarcloud analysis by @lewismc in https://github.com/tagbase/tagbase-server/pull/94
* Update pytest requirement from ~=7.1.1 to ~=7.1.2 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/95
* Bump werkzeug from 2.1.1 to 2.1.2 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/96
* Bump connexion[swagger-ui] from 2.13.0 to 2.13.1 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/98
* Bump flask from 2.1.1 to 2.1.2 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/97
* ISSUE-99 Implement new schema updates to tagbase-schema.sql to accomodate multiple position dataset solutions per tag deployment by @lewismc in https://github.com/tagbase/tagbase-server/pull/100
* Bump pytest-randomly from 3.11.0 to 3.12.0 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/102
* ISSUE-82 Address ingestion issue(s) with eTUFF-tuna590051-debug.txt by @lewismc in https://github.com/tagbase/tagbase-server/pull/101


**Full Changelog**: https://github.com/tagbase/tagbase-server/compare/v0.5.0...v0.6.0

## [v0.5.0] - 2022-04-01

## What's Changed
* ISSUE-26 Add POST capability to openapi /ingest/etuff path by @lewismc in https://github.com/tagbase/tagbase-server/pull/65
* Update pytest requirement from ~=7.1.0 to ~=7.1.1 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/67
* ISSUE-43 Augment OpenAPI spec with a netCDF ingestion capability by @lewismc in https://github.com/tagbase/tagbase-server/pull/69
* ISSUE-71 Add Python Test Coverage to Sonarcloud analysis by @lewismc in https://github.com/tagbase/tagbase-server/pull/76
* ISSUE-68 Upgrade to pgAdmin 6.7 by @lewismc in https://github.com/tagbase/tagbase-server/pull/77
* ISSUE-79 Implement host-based persistent disk storage for the PostgreSQL service by @lewismc in https://github.com/tagbase/tagbase-server/pull/85
* ISSUE-78 Augment OpenAPI with /tag path by @lewismc in https://github.com/tagbase/tagbase-server/pull/86
* Bump flask from 2.0.3 to 2.1.0 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/89
* Bump werkzeug from 2.0.3 to 2.1.0 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/90
* Bump connexion[swagger-ui] from 2.12.0 to 2.13.0 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/88
* Bump flask from 2.1.0 to 2.1.1 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/91


**Full Changelog**: https://github.com/tagbase/tagbase-server/compare/v0.4.0...v0.5.0

## [v0.4.0] - 2022-03-18

## What's Changed
* ISSUE-29 Address existing IBM/openapi-validator issues in openapi.yaml by @lewismc in https://github.com/tagbase/tagbase-server/pull/46
* ISSUE-45 Switch to a production web server by @lewismc in https://github.com/tagbase/tagbase-server/pull/53
* ISSUE-54 Add 'sonar.python.version' flag to sonarcloud.io analysis by @lewismc in https://github.com/tagbase/tagbase-server/pull/55
* ISSUE-6 Add unit and integration testing to Github Actions by @lewismc in https://github.com/tagbase/tagbase-server/pull/59
* ISSUE-60 Implement restart policy for docker composition by @lewismc in https://github.com/tagbase/tagbase-server/pull/61
* Address Python deprecations and augment tox.ini configuration by @lewismc in https://github.com/tagbase/tagbase-server/pull/62
* Update pytest requirement from ~=7.0.1 to ~=7.1.0 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/63


**Full Changelog**: https://github.com/tagbase/tagbase-server/compare/v0.3.0...v0.4.0

## [v0.3.0] - 2022-03-05

## What's Changed
* Expose and map PostgreSQL service port to public 5432 port by @lewismc in https://github.com/tagbase/tagbase-server/pull/1
* Fix issue with Timzone and update from Swagger 2.0 to OpenAPI 3.0.0 by @lewismc in https://github.com/tagbase/tagbase-server/pull/3
* ISSUE-8 Upgrade openapi specification to 3.0.3 by @lewismc in https://github.com/tagbase/tagbase-server/pull/13
* ISSUE-12 Update the entire python-flask server with new OpenAPI specification by @lewismc in https://github.com/tagbase/tagbase-server/pull/15
* ISSUE-9  Establish Dependabot for automating dependency-related pull requests by @lewismc in https://github.com/tagbase/tagbase-server/pull/16
* ISSUE-5 Perform sonarcloud.io automated static source code analysis of tagbase-server closes #5 by @lewismc in https://github.com/tagbase/tagbase-server/pull/22
* ISSUE-14 Upgrade pgadmin4 from 6.1 --> 6.4 closes 14 by @lewismc in https://github.com/tagbase/tagbase-server/pull/23
* Bump flask-testing from 0.8.0 to 0.8.1 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/17
* ISSUE-24 Create Black code formatter Github Action by @lewismc in https://github.com/tagbase/tagbase-server/pull/25
* Bump pytest-randomly from 1.2.3 to 3.11.0 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/21
* Bump werkzeug from 0.16.1 to 2.0.3 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/30
* Update pytest requirement from ~=4.6.7 to ~=7.0.1 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/31
* Bump flask from 1.1.2 to 2.0.3 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/32
* ISSUE-11 Upgrade to PostgreSQL 14 by @lewismc in https://github.com/tagbase/tagbase-server/pull/35
* ISSUE-36 Upgrade pgadmin4 service to 6.5 by @lewismc in https://github.com/tagbase/tagbase-server/pull/37
* ISSUE-28 Add openapi validation and linting to Github Actions by @lewismc in https://github.com/tagbase/tagbase-server/pull/38
* Bump connexion[swagger-ui] from 2.11.2 to 2.12.0 in /tagbase_server by @dependabot in https://github.com/tagbase/tagbase-server/pull/47
* ISSUE-48 Create release management guide by @lewismc in https://github.com/tagbase/tagbase-server/pull/49

## New Contributors
* @lewismc made their first contribution in https://github.com/tagbase/tagbase-server/pull/1
* @dependabot made their first contribution in https://github.com/tagbase/tagbase-server/pull/17

**Full Changelog**: https://github.com/tagbase/tagbase-server/commits/v0.3.0
