cc -std=c11 -Wall -Wextra -Werror -Ipackage/include consumer.c package/lib/libmechdeflate.a -liconv -lresolv -lz -Wl\,-map\,consumer.map -o consumer 
