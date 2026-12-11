# journal
 
## 1. Assignment understanding and provided data shape analysis

- At this step I am reading the assignment and analyzing the shape of the data in the csv files to help me prepare my own mental model of the domain.
- The assignment is clear enough to start with, but before I start modeling the overview, I want to look at the CSV files. 
- Becasue the data is quite extensive, I will use AI to help me find inconsistencies and to be aware of from the beggining. I am aiming potential traps like duplicate records or rows with more columns than the cvs defines.
- in fact I will draft in initial data relation model before handling it to the AI agent to look for inconsistencies, having this context will help the agent infer better resoning and get better results with inconsistent data. 
- claude reported some details that can change my initial moedel, I am taking note for reference and will continue: 
  - parts can have two suppliers
  - toys can belong to two finishers, 
  - Missing address and city,
  - repeated factory names
  - unused records
  - copy paste from claude: "The CSVs are structurally clean: there are no rows with extra columns and no exact duplicate rows. **The real trap is that `toy_id` and `part_id` aren't unique**, which breaks two relations in your draft model."

## 2. Spec overview definition 

1. I took some time defining the overview (00-overview.md). My choice is to spend more time making sure the specs are clear, because most of the code will be done by agetns. 
2. Some decisions were made based the issues claude and I identified earlier with the provided data, and they are either open questions or a decision in the overview. I will be adding more as I continue. 
3.  Started to reason about an upgraded data model with claude, and it went ahead of itself and added I think almost all columns. I am logging this to state that my initial idea at this point was just to refine the relations and not necessarely describe the whole schema. I will keep using it for as it seems to make sense. 
4. I noticed I started using toom uch time writing specs manually so I am letting claude write them for me based on the iterations I am having with it for each part that I am specing. I am trying to list decision made so it is clear how I disagree with clade based on my initial suggestions. 

## 3. Data import spec 

1. I made a choice to ignore most data that is not respecting the rules I picked, for simplicity and consistency. Those records will be reported with the reason why they were discarded, provided in separate csv files
2. I finished this spec, and I will start with some coding next. I want to have some technical overview before I spec further,  because python (mainly it s ecosystem) is not a language that I am super fluent at. 

## 4. BE foundation 

1. I reasoned with claude by comparing my knowledge and terminology in the PHP/Laravel ecosystem and resoning about Python ecosystem equivalents. The focus was mainly database abstraction layer, api, testing and migrations. My point is to prove knowledge is transferable. 
2. Running the health endpoint works.

## 5. Data import spec implementation

1. My goal is now to start implemenmting this and have the database ready with the imported data. I will take it requirement by requirement, tackling them together when applicable.
2. Second batch can already import data: 
```
uv run python -m app.importer
finishers                 8
parts                     0
suppliers                50
factories               232
toys                      0
bill_of_materials         0
part_sources              0
```
3. I finished importing, data on sqlite looks ok and clean

## 6. auth isolation spec

1. The detials about user seeding and the very simple authentication layer are defined, as per the assesment
2. I opted to add a single place where any user can be impersonated and that simulates authentication

## 7. user selection/authenticaion + FE boilerplate

1. first implement user seeding, then I am adding the FE boilerplate code with the first user selection screen next
2. FE stack ready, connected with api specs from the BE
3. user picker added, now I am sure both fe and be are working without any major tech hiccup, so I will finish epccing everything else, then implement.

## 8. remaining spec

1. I Am getting short on time, I invested most of it polishing, modeling and understanding the model. At this point the spec is ready, and I am commiting all of them together to save time, ideally I would add them separately. Additionally I am scoping out some features (listed in the spec files what is scoped out).
2. I am keeping the UI very shallow and simple, creating UI from scratch is not on my strong side, so instead of tackling issues I know are common, I chose to list them as out for now due to time.

## 9. toys and suppliers API

1. Claude split the remaining requirements into three chunks, and this commit is the first one: the token check, toys and suppliers API. I didn't like having queries inside the routes, so I asked for a service class tied to the signed-in finisher, so a route cannot query another user's data by accident. 2. The files in /app were fine in the beginning while I was figuring out how to work with this python stack. Now more components are being added so I moved things around, so files are grouped by role.
2. The files in /app were fine in the beginning while I was figuring out how to work with this python stack. Now more components are being added so I moved things around, so files are grouped by role. (this message belonged to the previous commit, I did not save the readme before)

## 10. flags and affected toys API

1. This is the second chunk. A finisher can now flag a supplier, and the API tells which toys are affected and through which parts. Affected toys are calculated on each request instead of stored, so they cannot be out of date.

## 11. toys, toy detail and suppliers screens

1. This is the last chunk, so all the requirements are now implemented. A finisher can see which toys are affected and why, and flag a supplier after confirming it.
2. I also checked with claude which shortcuts were taken in the UI (deliberaly asked it to because I am out of time). The main shortcuts are no automated frontend tests and no URLs for the screens, and I am keeping both out due to time. With more time I would start with the tests, because a mistake in the UI could hide an affected toy.
3. I added a router, it was horible to navigate the app without it. 
4. I added one last addtion contradicting the specfirst approach. This was very minor so I asked claude directly to add the flag button to the toy detail page. It has one side effect with the `supplier_toy_count` attribute missing in the context (it was added), but I left it as it. 
