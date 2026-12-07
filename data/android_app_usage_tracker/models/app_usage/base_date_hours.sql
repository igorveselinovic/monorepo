{{ config(materialized='table') }}

with recursive dates as (
  select
    date('2026-10-24') as date
  union all
  select
    date(date, '+1 day')
  from dates
  where
    date < date('now')
),

hours as (
  select
    0 as hour
  union all
  select
    hour + 1
  from hours
  where
    hour < 23
)

select
  date,
  hour,
  datetime(date, '+' || hour || ' hours') as timestamp
from dates

left join hours
on true
