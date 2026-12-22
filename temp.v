module top(
  input  [7:0]  a, b, c,
  output [16:0] y
);
  assign y = (a * (b + c));
endmodule
