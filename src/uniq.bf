uniq drops lines equal to the line before
>>>>>>>                                 to node zero
>>,                                     read first byte
[                                       for each line
>>>+                                    loop flag on first node
[                                       for each byte of the line
-                                       clear loop flag
<<<<<[-]+                               mark node
>>>>[-]                                 clear t
>>[-]                                   clear u
<<<<<[->>>+<<<]                         move p to t
>[-<+>>>>>+<<<<]                        copy c to p and u
>>[->>-<<]                              u becomes c minus old p
>>[[-]<<<[-]+>>>]                       if u set differs flag
<<<<<[->>>+>>+<<<<<]                    copy p to t and u
>>>[-<<<+>>>]                           put p back
>>----------                            u minus newline
[[-]<<+>>]                              t is 1 if not newline
+                                       u is 1 for now
<<[->+>-<<]                             u is 0 if t is set else 1
>[-<+>]                                 put t back
<[                                      if not newline
<[->>>>>>>+<<<<<<<]                     carry flag to next node
>>>>>>>>[-]                             clear next t
>>[-]                                   clear next u
<<+                                     flag for end of file
<<,                                     read next byte
[->>>>+<<<<>>[-]<<]                     move byte to u and clear flag
>>[-<<++++++++++>>]                     at end of file use newline
>>[-<<<<+>>>>]                          move byte back to c
<+                                      loop flag on next node
<                                       stop on next t
]                                       end if
>                                       to loop flag
]                                       end of line
<<[                                     if the line differs
-                                       clear flag
<<<                                     to mark of last node
[<<<<<<<]                               walk back to start
>>>>>>>>>>>                             to t of node zero
[<<<.>>>>>>>>>>]                        print bytes before the newline
<<<.                                    print the newline
<[<<<<<<<]                              walk back to start
>>>                                     to a cell that is zero
]                                       end if
<<<                                     to start or to mark of last node
[<<<<<<<]                               walk back to start
>>>>>>>>>                               to c of node zero
,                                       read first byte of next line
]                                       end for each line
