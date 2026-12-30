// Shared centreline for food, koi snouts and surface rings.
float koiLength(float id){
    return id<.5?1.:(id<1.5?.856:(id<2.5?.961:(id<3.5?.687:.849)));
}
float koiAngle(float id,float t){
    float speed=t*(id<2.?.371:.254);
    return (speed+.16*sin(speed*1.533+id))*(id<2.?-1.:1.)+(id<2.?id*3.141593:(id-2.)*2.094395);
}
float mealTime(float j){return 4.45+.26*j;}
float2 koiMouth(float id,float t){
    float lane=id<2.?.271:.641;
    float a=koiAngle(id,t)+(id<2.?-1.:1.)*.212*koiLength(id)/lane;
    return float2(.667,.13)+float2(cos(a),.844*sin(a))*lane;
}
float2 mealSpot(float j,float start){
    return koiMouth(fmod(j,5.),start+mealTime(j));
}
