{{ config(materialized='table') }}

with recursive max_datetime as (
  select
    datetime(max(endtime) / 1000000000, 'unixepoch') as max_datetime,
    date(datetime(max(endtime) / 1000000000, 'unixepoch')) as max_datetime_date,
    cast(strftime('%H', datetime(max(endtime) / 1000000000, 'unixepoch')) as integer) as max_datetime_hour
  from
    {{ source('activity_watch', 'events') }}
),

dates as (
  select
    date('2026-10-24') as date
  union all
  select
    date(date, '+1 day')
  from dates
  where
    date < (select max_datetime_date from max_datetime)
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

where
  not (
    date = (select max_datetime_date from max_datetime)
    and hour > (select max_datetime_hour from max_datetime)
  )
