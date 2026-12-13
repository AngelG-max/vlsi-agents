module adder_tb;
  reg [3:0] a, b;
  wire [3:0] sum;
  wire cout;
  adder dut(a, b, sum, cout);
  initial begin
    a = 3; b = 5; #1;
    if ({cout, sum} == 8) $display("PASS"); else $display("FAIL");
    a = 15; b = 1; #1;
    if ({cout, sum} == 16) $display("PASS"); else $display("FAIL");
    $finish;
  end
endmodule