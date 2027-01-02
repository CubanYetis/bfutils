fold at 80 columns and tabs move to the next multiple of eight
backspace goes back one and return goes to column zero
>>>>                    go to s
[-]                     clear s
++++++++                set s to 8
<<                      go to z
[-]                     clear z
++++++++++              set z to 10
<<                      go to byte
,                       read first byte
[                       loop while bytes
--------                test byte
[                       copy loop
-                       take one from byte
>>>>>                   go to x
+                       give one to x
>                       go to y
+                       and one to y
<<<<<<                  go to byte
]                       end copy loop
>>>>>>                  go to y
[                       restore loop
-                       take one from y
<<<<<<                  go to byte
+                       give it back to byte
>>>>>>                  go to y
]                       end restore loop
>                       go to stage zero flag
+                       arm stage zero
<<                      go to x
[                       stage test loop
[-]                     clear x
>>                      go to stage zero flag
-                       not zero
>                       go to stage other flag
+                       was other
<<<                     go to x
]                       end stage test
>>                      go to stage zero flag
[                       if matched
-                       clear flag
<<<<                    go to r
[                       copy loop
-                       take one from r
>>                      go to x
+                       give one to x
>                       go to y
+                       and one to y
<<<                     go to r
]                       end copy loop
>>>                     go to y
[                       restore loop
-                       take one from y
<<<                     go to r
+                       give it back to r
>>>                     go to y
]                       end restore loop
>>>                     go to zero flag
+                       arm zero flag
<<<<                    go to x
[                       test loop
[-]                     clear x
>>>>                    go to zero flag
-                       not zero
>                       go to other flag
+                       was other
<<<<<                   go to x
]                       end test loop
>>>>                    go to zero flag
[                       if zero
-                       clear zero flag
<<<<<<<<                go to q
[                       copy loop
-                       take one from q
>>>>                    go to x
+                       give one to x
>                       go to y
+                       and one to y
<<<<<                   go to q
]                       end copy loop
>>>>>                   go to y
[                       restore loop
-                       take one from y
<<<<<                   go to q
+                       give it back to q
>>>>>                   go to y
]                       end restore loop
<                       go to x
[                       if not zero
[-]                     clear x
<<<<                    go to q
-                       previous stop
>                       go to z
+                       mirror
>                       go to r
+++++++                 seven past the stop
>                       go to s
-------                 one to the stop
>                       go to x
]                       end if not zero
>>>>                    go to zero flag
]                       end if zero
>                       go to other flag
[                       if other
-                       clear other flag
<<<<<<<                 go to r
-                       one column back
>                       go to s
+                       one more to the stop
>>>>>>                  go to other flag
]                       end if other
<<<<<<<<<<              go to byte
++++++++                make the byte
.                       print it
>>>>>>>                 go to stage zero flag
]                       end matched
>                       go to stage other flag
[                       if not matched
-                       clear flag
<<<<<<<<                go to byte
-                       test byte
[                       copy loop
-                       take one from byte
>>>>>                   go to x
+                       give one to x
>                       go to y
+                       and one to y
<<<<<<                  go to byte
]                       end copy loop
>>>>>>                  go to y
[                       restore loop
-                       take one from y
<<<<<<                  go to byte
+                       give it back to byte
>>>>>>                  go to y
]                       end restore loop
>                       go to stage zero flag
+                       arm stage zero
<<                      go to x
[                       stage test loop
[-]                     clear x
>>                      go to stage zero flag
-                       not zero
>                       go to stage other flag
+                       was other
<<<                     go to x
]                       end stage test
>>                      go to stage zero flag
[                       if matched
-                       clear flag
<<<<<                   go to z
[                       copy loop
-                       take one from z
>>>                     go to x
+                       give one to x
>                       go to y
+                       and one to y
<<<<                    go to z
]                       end copy loop
>>>>                    go to y
[                       restore loop
-                       take one from y
<<<<                    go to z
+                       give it back to z
>>>>                    go to y
]                       end restore loop
>>>                     go to zero flag
+                       arm zero flag
<<<<                    go to x
[                       test loop
[-]                     clear x
>>>>                    go to zero flag
-                       not zero
>                       go to other flag
+                       was other
<<<<<                   go to x
]                       end test loop
>>>>                    go to zero flag
[                       if zero
-                       clear zero flag
>>                      go to scratch
[-]                     clear scratch
++++++++++              set scratch to 10
.                       print newline
[-]                     clear scratch
<<<<<<<<<<              go to q
[-]                     clear q
>                       go to z
[-]                     clear z
++++++++++              set z to 10
>                       go to r
[-]                     clear r
>                       go to s
[-]                     clear s
++++++++                set s to 8
>>>>>                   go to zero flag
]                       end if zero
>                       go to other flag
[-]                     clear other flag
<<<<<<<<<               go to q
+                       next stop
>                       go to z
-                       mirror
>                       go to r
[-]                     clear r
>                       go to s
[-]                     clear s
++++++++                set s to 8
<<<<                    go to byte
+++++++++               make the byte
.                       print it
>>>>>>>                 go to stage zero flag
]                       end matched
>                       go to stage other flag
[                       if not matched
-                       clear flag
<<<<<<<<                go to byte
-                       test byte
[                       copy loop
-                       take one from byte
>>>>>                   go to x
+                       give one to x
>                       go to y
+                       and one to y
<<<<<<                  go to byte
]                       end copy loop
>>>>>>                  go to y
[                       restore loop
-                       take one from y
<<<<<<                  go to byte
+                       give it back to byte
>>>>>>                  go to y
]                       end restore loop
>                       go to stage zero flag
+                       arm stage zero
<<                      go to x
[                       stage test loop
[-]                     clear x
>>                      go to stage zero flag
-                       not zero
>                       go to stage other flag
+                       was other
<<<                     go to x
]                       end stage test
>>                      go to stage zero flag
[                       if matched
-                       clear flag
<<<<<<                  go to q
[-]                     clear q
>                       go to z
[-]                     clear z
++++++++++              set z to 10
>                       go to r
[-]                     clear r
>                       go to s
[-]                     clear s
++++++++                set s to 8
<<<<                    go to byte
++++++++++              make the byte
.                       print it
>>>>>>>                 go to stage zero flag
]                       end matched
>                       go to stage other flag
[                       if not matched
-                       clear flag
<<<<<<<<                go to byte
---                     test byte
[                       copy loop
-                       take one from byte
>>>>>                   go to x
+                       give one to x
>                       go to y
+                       and one to y
<<<<<<                  go to byte
]                       end copy loop
>>>>>>                  go to y
[                       restore loop
-                       take one from y
<<<<<<                  go to byte
+                       give it back to byte
>>>>>>                  go to y
]                       end restore loop
>                       go to stage zero flag
+                       arm stage zero
<<                      go to x
[                       stage test loop
[-]                     clear x
>>                      go to stage zero flag
-                       not zero
>                       go to stage other flag
+                       was other
<<<                     go to x
]                       end stage test
>>                      go to stage zero flag
[                       if matched
-                       clear flag
<<<<<<                  go to q
[-]                     clear q
>                       go to z
[-]                     clear z
++++++++++              set z to 10
>                       go to r
[-]                     clear r
>                       go to s
[-]                     clear s
++++++++                set s to 8
<<<<                    go to byte
+++++++++++++           make the byte
.                       print it
>>>>>>>                 go to stage zero flag
]                       end matched
>                       go to stage other flag
[                       if not matched
-                       clear flag
<<<<<<                  go to z
[                       copy loop
-                       take one from z
>>>                     go to x
+                       give one to x
>                       go to y
+                       and one to y
<<<<                    go to z
]                       end copy loop
>>>>                    go to y
[                       restore loop
-                       take one from y
<<<<                    go to z
+                       give it back to z
>>>>                    go to y
]                       end restore loop
>>>                     go to zero flag
+                       arm zero flag
<<<<                    go to x
[                       test loop
[-]                     clear x
>>>>                    go to zero flag
-                       not zero
>                       go to other flag
+                       was other
<<<<<                   go to x
]                       end test loop
>>>>                    go to zero flag
[                       if zero
-                       clear zero flag
>>                      go to scratch
[-]                     clear scratch
++++++++++              set scratch to 10
.                       print newline
[-]                     clear scratch
<<<<<<<<<<              go to q
[-]                     clear q
>                       go to z
[-]                     clear z
++++++++++              set z to 10
>                       go to r
[-]                     clear r
>                       go to s
[-]                     clear s
++++++++                set s to 8
>>>>>                   go to zero flag
]                       end if zero
>                       go to other flag
[-]                     clear other flag
<<<<<<<                 go to r
+                       one column on
>                       go to s
-                       one less to the stop
[                       copy loop
-                       take one from s
>                       go to x
+                       give one to x
>                       go to y
+                       and one to y
<<                      go to s
]                       end copy loop
>>                      go to y
[                       restore loop
-                       take one from y
<<                      go to s
+                       give it back to s
>>                      go to y
]                       end restore loop
>>>                     go to zero flag
+                       arm zero flag
<<<<                    go to x
[                       test loop
[-]                     clear x
>>>>                    go to zero flag
-                       not zero
>                       go to other flag
+                       was other
<<<<<                   go to x
]                       end test loop
>>>>                    go to zero flag
[                       if zero
-                       clear zero flag
<<<<<<                  go to r
[-]                     clear r
>                       go to s
++++++++                eight to the next stop
<<<                     go to q
+                       next stop
>                       go to z
-                       mirror
>>>>>>>                 go to zero flag
]                       end if zero
>                       go to other flag
[-]                     clear other flag
<<<<<<<<<<              go to byte
+++++++++++++           make the byte
.                       print it
>>>>>>>>                go to stage other flag
]                       end not matched
]                       end not matched
]                       end not matched
]                       end not matched
<<<<<<<<                go to byte
,                       read next byte
]                       end of loop
