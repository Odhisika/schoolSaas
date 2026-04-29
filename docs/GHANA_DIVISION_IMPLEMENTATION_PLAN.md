# Ghana School Division Implementation Plan

## Goal

Model a Ghanaian school the way schools are actually run:

- one school can contain multiple divisions
- each division contains grade levels
- each grade level can have one or many streams/class arms like `2A`, `2B`, `2C`
- subject offerings vary by division and grade
- each stream can have its own class teacher, student count, fees, attendance, timetable, and results

This plan is designed against the current Django codebase, which is still mostly "flat class" based.

## What Ghana's structure looks like

### 1. Official structure

NaCCA's curriculum overview says Ghana basic education is:

- 2 years of Kindergarten
- 6 years of Primary
- 3 years of Junior High School

NaCCA also breaks the system into key phases:

- Key Phase 1: KG 1 to KG 2
- Key Phase 2: Basic 1 to Basic 3
- Key Phase 3: Basic 4 to Basic 6
- Key Phase 4: JHS 1 to JHS 3
- Key Phase 5: SHS 1 to SHS 3

GES also categorizes schools at the school level as:

- Pre-Primary
- Primary
- JHS
- SHS
- SHTS

### 2. What schools do in practice

In many Ghanaian private and combined schools, the school is operationally split into divisions such as:

- Creche
- Kindergarten
- Primary
- JHS

Important distinction:

- official basic education starts at KG, not Creche
- Creche/Nursery is common in practice, but should be treated as an optional school-defined division, not a nationally hardcoded academic phase

### 3. Streams/class arms

Schools often split one grade into multiple streams because of enrollment:

- Class 2A
- Class 2B
- Class 2C

All of those are still the same grade level, but they are different operational classrooms with:

- different class teachers
- different student counts
- different room assignments
- sometimes different timetable arrangements

### 4. Subject structure by level

Based on NaCCA materials:

- KG uses integrated learning areas rather than the same subject breakdown used later
- Primary uses subject-based curriculum with different coverage by grade band
- JHS uses the Common Core Programme with a broader subject set

Recommended system behavior:

- seed defaults from Ghana curriculum
- keep subject offerings configurable per school, grade, and academic year
- never hardcode one subject list for all classes

## Current repo mismatch

The current implementation is too flat for this structure.

### Current issues in code

- [apps/classes/models.py](/home/lig/Desktop/ghana_school_saas/apps/classes/models.py:8) stores one `Class` with a hardcoded `level` and optional `section`
- [apps/tenants/models.py](/home/lig/Desktop/ghana_school_saas/apps/tenants/models.py:14) stores only one coarse `school_type` value like `primary`, `jhs`, or `combined`
- [apps/students/models.py](/home/lig/Desktop/ghana_school_saas/apps/students/models.py:49) stores only `current_class`
- [apps/subjects/models.py](/home/lig/Desktop/ghana_school_saas/apps/subjects/models.py:36) assigns subjects directly to a class and teacher
- [apps/grades/models.py](/home/lig/Desktop/ghana_school_saas/apps/grades/models.py:17) stores grades directly against one class
- [apps/attendance/models.py](/home/lig/Desktop/ghana_school_saas/apps/attendance/models.py:24), [apps/timetable/models.py](/home/lig/Desktop/ghana_school_saas/apps/timetable/models.py:21), and [apps/fees/models.py](/home/lig/Desktop/ghana_school_saas/apps/fees/models.py:21) all depend on that same flat class model

### Why this is a problem

The current model can represent `JHS 1A`, but it cannot cleanly answer:

- which division does this class belong to?
- what is the parent grade of `2B`?
- which subjects belong to Primary 2 versus JHS 2?
- how do we seed KG differently from Primary?
- how do we keep one school with KG + Primary + JHS under one tenant without abusing `school_type='combined'`?

It also hardcodes grading assumptions that should be configurable:

- [apps/grades/models.py](/home/lig/Desktop/ghana_school_saas/apps/grades/models.py:26) assumes `class_score 40 + exam_score 60`
- WAEC's BECE overview describes a different official weighting for the exam context

That means assessment configuration should not be globally hardcoded.

## Recommended target model

Keep `Tenant` as the school. Add an academic hierarchy under it.

### 1. `SchoolDivision`

Represents the top internal section of a school.

Suggested fields:

- `school`
- `name` -> `Creche`, `Kindergarten`, `Primary`, `JHS`
- `code` -> `CRECHE`, `KG`, `PRIMARY`, `JHS`
- `division_type` -> enum for known Ghana defaults plus `custom`
- `sort_order`
- `is_official_basic_education` -> true for KG/Primary/JHS
- `is_active`

Why:

- one tenant can now have multiple divisions
- `combined` becomes data, not a special case

### 2. `GradeLevel`

Represents the parent grade/year inside a division.

Suggested fields:

- `school`
- `division`
- `name` -> `KG 1`, `KG 2`, `Primary 1`, `Primary 2`, `JHS 1`
- `short_name` -> `KG1`, `P2`, `JHS1`
- `official_basic_code` -> `B1`, `B2`, `B3`, `B4`, `B5`, `B6`, where useful
- `numeric_order`
- `key_phase`
- `is_active`

Why:

- this becomes the parent for streams
- it allows both common school labels (`Primary 2`) and official curriculum mapping (`B2`)

### 3. Reposition current `Class` as a stream/class arm

Do not treat `Class` as the grade itself anymore.

Suggested changes to `Class`:

- add `division`
- add `grade_level`
- rename semantic meaning of `section` to stream/arm
- keep `name` as computed display label, for example `Primary 2A`
- add `stream_code` -> `A`, `B`, `C`
- keep `class_teacher`, `capacity`, `room_number`, `is_active`

New rule:

- `GradeLevel = Primary 2`
- `Class = Primary 2A`

### 4. `StudentEnrollment`

Do not rely only on `Student.current_class`.

Suggested new model:

- `student`
- `school`
- `academic_year`
- `division`
- `grade_level`
- `class_stream`
- `status`
- `start_date`
- `end_date`
- `promoted_from_enrollment`

Why:

- keeps class history
- supports promotions year to year
- supports transfers between `2A` and `2B`

Keep `Student.current_class` temporarily for backward compatibility, then migrate reads gradually.

### 5. `CurriculumSubjectOffering`

Subjects should be attached to the grade/division structure, not only to one stream.

Suggested new model:

- `school`
- `division`
- `grade_level`
- `subject`
- `academic_year`
- `is_core`
- `is_optional`
- `is_active`
- `weekly_periods`
- `display_order`

Why:

- all `Primary 2` streams normally share the same subject set
- teachers can still be assigned per stream later

### 6. Split homeroom teacher from subject teacher assignment

Current system partly does this already through:

- `Class.class_teacher`
- `SubjectAssignment.teacher`

But it needs academic-year awareness.

Recommended:

- keep stream/homeroom teacher assignment at class-stream level
- make subject assignment point to `CurriculumSubjectOffering`
- optionally assign by stream if a school uses different teachers for `2A` and `2B`

### 7. `AssessmentScheme`

Assessment and grading should be configurable by division or grade band.

Suggested fields:

- `school`
- `name`
- `applies_to_division`
- `applies_to_grade_level`
- `class_work_weight`
- `exam_weight`
- `grading_scale_type` -> `descriptor`, `numeric_9_point`, `letter_band`, `percentage_only`
- `grading_json`

Why:

- KG often needs descriptors, not exam-style grades
- Primary/JHS internal reports may differ by school
- national exam scales should not be hardcoded into every class result

## Ghana default seeding

Seed a new school with configurable defaults.

### Division defaults

Recommended default pack for a combined Ghana basic school:

- Creche (optional, off by default for public/basic-only schools)
- Kindergarten
- Primary
- JHS

### Grade defaults

Recommended grade seed:

- Creche: `Creche 1`, `Creche 2` as optional custom grades if the school enables Creche
- Kindergarten: `KG 1`, `KG 2`
- Primary: `Primary 1` to `Primary 6`
- JHS: `JHS 1` to `JHS 3`

Also store official mapping where useful:

- `Primary 1 = B1`
- `Primary 2 = B2`
- `Primary 3 = B3`
- `Primary 4 = B4`
- `Primary 5 = B5`
- `Primary 6 = B6`

### Subject defaults

Recommended seed strategy:

- KG: integrated learning areas
- Primary: subject defaults by lower/upper primary
- JHS: Common Core default subjects

Recommended seed packs:

#### KG

- Language and Literacy
- Numeracy
- Creative Arts
- Our World and Our People

#### Primary 1 to Primary 3

- English
- Mathematics
- Science
- History
- Creative Arts
- Our World and Our People
- Religious and Moral Education
- Physical Education
- Ghanaian Language

School-configurable additions:

- Computing if the school teaches it early
- French if the school teaches it early

#### Primary 4 to Primary 6

- English
- Mathematics
- Science
- History
- Creative Arts
- Our World and Our People
- Religious and Moral Education
- Physical Education
- Ghanaian Language
- French
- Computing

#### JHS 1 to JHS 3

- English Language
- Mathematics
- Science
- Social Studies
- Ghanaian Language
- Religious and Moral Education
- Creative Arts and Design
- Career Technology
- Computing
- Physical and Health Education
- French
- Arabic as optional, depending on school

Important:

- do not force one immutable subject list
- store defaults as seed templates
- let the school admin edit offerings per academic year

## Data migration strategy

Use a backward-compatible rollout.

### Phase 1: add new tables, do not break old screens

Add:

- `SchoolDivision`
- `GradeLevel`
- `StudentEnrollment`
- `CurriculumSubjectOffering`
- `AssessmentScheme`

Add nullable foreign keys to `Class`:

- `division`
- `grade_level`
- `stream_code`

### Phase 2: backfill existing data

Map existing `Class.level` values:

- `P1-P6` -> division `Primary`, matching grade levels
- `JHS1-JHS3` -> division `JHS`, matching grade levels
- `SHS1-SHS3` -> division `SHS` if you want future compatibility, even if not in current user scope

Map `Class.section`:

- blank -> default stream like `A` or null
- `A/B/C` -> `stream_code`

Backfill `Class.name` only as display:

- `P2 + A` -> `Primary 2A`
- `JHS1 + B` -> `JHS 1B`

Create `StudentEnrollment` rows from:

- `Student.current_class`
- current tenant academic year

### Phase 3: shift reads to new hierarchy

Update screens and queries so they filter by:

- division
- grade level
- stream/class arm

Typical flow:

1. choose division
2. choose grade level
3. choose stream
4. show students, timetable, attendance, grades, fees

### Phase 4: migrate subject logic

Today:

- `SubjectAssignment` directly links `subject + teacher + class`

Target:

- `CurriculumSubjectOffering` declares what a grade studies
- teacher assignment links that offering to a stream or grade

This will stop the same subject from being redundantly recreated for every class arm.

### Phase 5: migrate grading and report cards

Replace hardcoded assumptions with a school-configurable scheme:

- KG can use descriptive progress
- Primary can use percentage plus remarks
- JHS can use school internal grading
- exam-specific mappings can be configured separately

## UI and workflow changes

### School setup

Replace single `school_type` thinking with division setup:

- choose enabled divisions
- seed grades automatically
- optionally enable Creche

### Class creation

Current form:

- name
- level
- section

Target form:

- division
- grade level
- stream/class arm
- generated display name preview
- class teacher
- capacity
- room

### Student admission

Target flow:

- admit student into division
- assign grade level
- assign stream
- create enrollment record

### Subject management

Target flow:

- manage school subject catalog once
- manage offerings by division/grade per academic year
- assign teachers after offerings exist

## Recommended implementation order in this repo

### Step 1

Add hierarchy models and migrations first.

### Step 2

Update `Class` admin, forms, and list views to show:

- division
- grade
- stream

### Step 3

Update student form and queries to use the new hierarchy.

### Step 4

Add curriculum offering screens before changing grade entry.

### Step 5

Update attendance, timetable, fees, and grades to read from `grade_level` and `class_stream` aware data.

### Step 6

Add school setup wizard for Ghana defaults.

## Acceptance criteria

The redesign is correct when the system can do all of these cleanly:

- one tenant can run KG + Primary + JHS together
- the school can optionally add Creche without pretending it is official basic education
- the system can represent `Primary 2` as a grade and `Primary 2A`, `2B`, `2C` as streams
- each stream can have its own class teacher and student count
- subject offerings can differ between KG, Primary, and JHS
- report cards and grade entry can be configured by level instead of using one hardcoded scheme for all
- promotion and historical class movement can be tracked per academic year

## Sources

Official and near-official references used for this plan:

- NaCCA curriculum overview: https://nacca.gov.gh/curriculum/
- NaCCA Standards-Based Curriculum subject listing: https://nacca.gov.gh/learning-areas-subjects/new-standards-based-curriculum-2019/
- NaCCA Common Core Programme subject listing: https://nacca.gov.gh/common-core-programme-ccp/
- NaCCA KG curriculum PDF: https://nacca.gov.gh/wp-content/uploads/2019/06/KG-Curriculum.pdf
- Ghana Education Service school categories: https://ges.gov.gh/page.php?slug=organisational-structure
- WAEC BECE overview: https://waecgh.org/athletics/bece-school/
- District Assembly note on creches/day care versus kindergarten in practice: https://atkda.gov.gh/day-care-centres-early-childhood-development-centres-2/
