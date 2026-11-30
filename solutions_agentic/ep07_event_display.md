# Episode 07: Event Display

## Question: Implement the selection and saving of run/lumi/event numbers
**Answer:**
```python
selected_indices = np.where(selection)[0]
for i in range(min(10, len(selected_indices))):
    idx = selected_indices[i]
    print('{}:{}:{}'.format(runNum[k][idx], lumiNum[k][idx], evtNum[k][idx]))
    text_file.write('{}:{}:{} \n'.format(runNum[k][idx], lumiNum[k][idx], evtNum[k][idx]))
```
**Explanation:**
The goal is to select a few interesting events (those that pass the signal region selection) for visualization in an event display. 
1. We use `np.where(selection)[0]` to get the indices of all events that passed the selection.
2. We then iterate through the first 10 of these indices.
3. For each index, we retrieve the corresponding `runNum`, `lumiSec`, and `evtNum` and write them to a text file in the format `run:lumi:event`.
This ensures that we only pick events that actually look like signal, rather than just the first 10 events in the ntuple.
