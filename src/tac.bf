>>>,        go to data cell of node zero and read a byte
[          loop while a byte was read
<+>        mark this node as present
----------  store byte minus ten so newline becomes zero
>>,        step to the next node and read its byte
]          end of the read loop
<<<        go to the mark of the last node
[          loop while an unprinted piece is left
<          step to the data cell of the node before the end
[<<]       walk left over data until a newline or the wall
>          step to the mark of the first node of the piece
[          loop over the nodes of the piece
-          clear the mark
>          step to the data cell
++++++++++  add ten back
.          print the byte
[-]+       leave a one as a trail for the walk back
>          step to the next mark
]          end of the print loop
<          step to the data cell of the last printed node
[<<]       walk back left over the trail to the newline or the wall
<          step to the mark of that node
]          end of the piece loop
