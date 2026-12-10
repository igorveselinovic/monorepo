{{ config(materialized='table') }}

with recursive events as (
  select
    base_events.id                                                          as id,
    base_events.bucketrow                                                   as bucketrow,
    base_events.starttime                                                   as starttime,
    base_events.endtime                                                     as endtime,
    min(
      base_events.endtime,
      base_events.starttime / 3600000000000 * 3600000000000 + 3600000000000
    )                                                                       as adjusted_endtime,
    base_events.data                                                        as data

  from
    {{ ref('base_events') }} as base_events

  union all

  select
    events.id + events.adjusted_endtime       as id,
    events.bucketrow                          as bucketrow,
    events.adjusted_endtime                   as starttime,
    events.endtime                            as endtime,
    min(
      events.endtime,
      events.adjusted_endtime + 3600000000000
    )                                         as adjusted_endtime,
    events.data                               as data
  from
    events
  where
    endtime > adjusted_endtime
)

select * from events
