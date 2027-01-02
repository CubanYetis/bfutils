>          go to the line counter
++++++++++  set the counter to ten lines left
<          back to the byte cell
,          read the first byte
[          loop while a byte was read
.          print the byte
>>+<<      set the newline flag in cell two
----------  subtract ten so a newline becomes zero
[          if the byte was not a newline
[-]        clear the byte
>>-<<      clear the newline flag
]          end of the not newline case
>>         go to the newline flag
[          if the flag is still set
-          clear the flag
<-         one line less is left
>          back to the flag cell
]          end of the newline case
<          go to the line counter
[->+>+<<]  copy the counter into cells two and three
>>[-<<+>>]  move the copy in cell three back to the counter
<          go to the copy in cell two
[          if lines are left
[-]        clear the copy
<<,        read the next byte into cell zero
>>         back to cell two which is zero
]          end of the read case
<<         go to the byte cell which is zero when done
]          end of the main loop
